import 'package:flutter/foundation.dart';
import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart';

/// The device-local SQLite database — the home of email metadata and agent
/// decisions (Phase 20, local-first).
///
/// Why SQLite and not `shared_preferences`: [ScheduledEventStore] can get away
/// with a JSON blob in preferences because a user's pending alarms are a short
/// list. The email corpus is not — it grows without bound, and preferences
/// rewrites the WHOLE blob on every change. This store is queried with filters
/// and ordered by date, which is what a database is for.
///
/// Why not `drift`: it needs `build_runner` and generated sources, and this
/// project has no codegen step at all. The row payload here is
/// `Email.toJson()` — the model's own serialisation — so unlike a mirrored
/// column-per-field schema there is no second definition to drift out of sync
/// when the model changes.
///
/// Indexed columns are duplicated OUT of the payload purely so SQL can filter
/// and sort on them. The payload stays the single source of truth; a column
/// that disagrees is a bug in [EmailLocalStore.upsert], not a second opinion.
class LocalDatabase {
  LocalDatabase._();

  static final LocalDatabase instance = LocalDatabase._();

  static const _fileName = 'sorted_local.db';

  /// Bump ONLY with a matching branch in [_migrate]. A user upgrading the app
  /// must never lose their local corpus — it is the only copy once the server
  /// stops archiving (Phase 3).
  static const _schemaVersion = 1;

  Database? _db;
  Future<Database>? _opening;

  /// Overridable in tests (`databaseFactoryFfi`) and to point at an in-memory
  /// database so a test never touches the real device file.
  @visibleForTesting
  static String? debugPathOverride;

  Future<Database> get database {
    final existing = _db;
    if (existing != null) return Future.value(existing);
    // Concurrent callers must share ONE open, or sqflite opens the file twice
    // and the second handle sees a locked database.
    return _opening ??= _open();
  }

  Future<Database> _open() async {
    try {
      final path = debugPathOverride ??
          p.join(await getDatabasesPath(), _fileName);
      final db = await openDatabase(
        path,
        version: _schemaVersion,
        onConfigure: (db) async {
          // Children must disappear with their email, and WAL keeps a read
          // during a write from blocking the UI isolate.
          await db.execute('PRAGMA foreign_keys = ON');
        },
        onCreate: (db, version) => _migrate(db, 0, version),
        onUpgrade: _migrate,
      );
      try {
        await db.rawQuery('PRAGMA journal_mode = WAL');
      } catch (e) {
        // Non-fatal: WAL is a performance choice, not a correctness one.
        debugPrint('[LocalDatabase] WAL unavailable: $e');
      }
      _db = db;
      return db;
    } catch (e) {
      // Let the next caller retry rather than caching a failed open forever.
      _opening = null;
      rethrow;
    }
  }

  Future<void> _migrate(Database db, int from, int to) async {
    if (from < 1) {
      await db.execute('''
        CREATE TABLE emails (
          id                TEXT    PRIMARY KEY,
          received_at       INTEGER NOT NULL,
          primary_category  TEXT    NOT NULL,
          priority          TEXT    NOT NULL,
          action_required   INTEGER NOT NULL,
          is_viewed         INTEGER NOT NULL,
          is_completed      INTEGER NOT NULL,
          is_active         INTEGER NOT NULL,
          snoozed_until     INTEGER,
          payload           TEXT    NOT NULL,
          updated_at        INTEGER NOT NULL
        )
      ''');
      // The inbox is always "newest first", optionally narrowed to the
      // attention feed — these two cover every list query the app makes.
      await db.execute(
        'CREATE INDEX idx_emails_received ON emails (received_at DESC)',
      );
      await db.execute(
        'CREATE INDEX idx_emails_active ON emails (is_active, received_at DESC)',
      );
      // Small key/value side table: the Phase 2 delivery cursor lives here, as
      // does the last successful refresh time.
      await db.execute('''
        CREATE TABLE meta (
          key   TEXT PRIMARY KEY,
          value TEXT NOT NULL
        )
      ''');
    }
  }

  /// Drops every row for the signed-out user. Called on logout: the local
  /// corpus is personal data and must not outlive the session on a shared
  /// device.
  Future<void> wipe() async {
    final db = await database;
    await db.transaction((txn) async {
      await txn.delete('emails');
      await txn.delete('meta');
    });
  }

  Future<void> close() async {
    await _db?.close();
    _db = null;
    _opening = null;
  }
}
