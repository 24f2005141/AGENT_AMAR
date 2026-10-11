import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:sqflite/sqflite.dart';

import '../../models/email.dart';
import 'local_database.dart';

/// Device-local persistence for the email corpus (Phase 20, local-first).
///
/// The stored row is `Email.toJson()` verbatim. The scalar columns beside it
/// exist ONLY so SQL can filter and sort; they are derived from the same model
/// on every write, so they cannot disagree with the payload unless [upsert] is
/// wrong.
///
/// Every method here is best-effort by design: a failure to read or write the
/// local cache must degrade to "we have no cache", never break the screen. The
/// caller ([LocalFirstEmailRepository]) decides what to do with an empty
/// result. That changes in Phase 3, when this becomes the only copy and a write
/// failure becomes real data loss worth surfacing.
class EmailLocalStore {
  EmailLocalStore({LocalDatabase? db}) : _db = db ?? LocalDatabase.instance;

  final LocalDatabase _db;

  static const _table = 'emails';

  // ---------------------------------------------------------------- writes

  /// Inserts or replaces one email. Safe to call repeatedly with the same row.
  Future<void> upsert(Email email) => upsertAll([email]);

  /// Batched upsert — one transaction for the whole page, so a 100-email
  /// refresh is a single commit rather than 100.
  Future<void> upsertAll(Iterable<Email> emails) async {
    final rows = emails.toList(growable: false);
    if (rows.isEmpty) return;
    try {
      final db = await _db.database;
      final batch = db.batch();
      final now = DateTime.now().millisecondsSinceEpoch;
      for (final e in rows) {
        batch.insert(
          _table,
          _toRow(e, now),
          conflictAlgorithm: ConflictAlgorithm.replace,
        );
      }
      await batch.commit(noResult: true);
    } catch (e) {
      debugPrint('[EmailLocalStore] upsertAll failed: $e');
    }
  }

  Future<void> delete(String id) async {
    try {
      final db = await _db.database;
      await db.delete(_table, where: 'id = ?', whereArgs: [id]);
    } catch (e) {
      debugPrint('[EmailLocalStore] delete failed: $e');
    }
  }

  // ----------------------------------------------------------------- reads

  /// Mirrors `EmailRepository.getEmails` filtering so a cached read and a live
  /// read return the same shape. Unknown/!null filters narrow; null is "any".
  Future<List<Email>> query({
    String? priority,
    String? category,
    bool? actionRequired,
    bool? viewed,
    bool? completed,
    bool? active,
    int limit = 100,
  }) async {
    try {
      final db = await _db.database;
      final where = <String>[];
      final args = <Object?>[];

      void eq(String col, Object? value) {
        if (value == null) return;
        where.add('$col = ?');
        args.add(value is bool ? (value ? 1 : 0) : value);
      }

      // Stored lowercase on write so the comparison is case-insensitive
      // without a function index.
      if (priority != null) eq('priority', priority.toLowerCase());
      if (category != null) eq('primary_category', category.toLowerCase());
      eq('action_required', actionRequired);
      eq('is_viewed', viewed);
      eq('is_completed', completed);
      eq('is_active', active);

      final rows = await db.query(
        _table,
        columns: const ['payload'],
        where: where.isEmpty ? null : where.join(' AND '),
        whereArgs: args.isEmpty ? null : args,
        orderBy: 'received_at DESC',
        limit: limit,
      );
      return _decodeAll(rows);
    } catch (e) {
      debugPrint('[EmailLocalStore] query failed: $e');
      return const [];
    }
  }

  Future<Email?> byId(String id) async {
    try {
      final db = await _db.database;
      final rows = await db.query(
        _table,
        columns: const ['payload'],
        where: 'id = ?',
        whereArgs: [id],
        limit: 1,
      );
      final decoded = _decodeAll(rows);
      return decoded.isEmpty ? null : decoded.first;
    } catch (e) {
      debugPrint('[EmailLocalStore] byId failed: $e');
      return null;
    }
  }

  /// Emails carrying a deadline, soonest first — backs the deadlines screen
  /// offline. Deadline lives inside the payload, so this filters in Dart; the
  /// corpus is a single user's mail, not a table worth a second index.
  Future<List<Email>> withDeadlines({int? withinHours, int limit = 100}) async {
    final all = await query(limit: 500);
    final now = DateTime.now();
    final cutoff =
        withinHours == null ? null : now.add(Duration(hours: withinHours));
    final matching = all.where((e) {
      final deadline = e.analysis.deadline;
      if (deadline == null) return false;
      if (cutoff != null && deadline.isAfter(cutoff)) return false;
      return true;
    }).toList()
      ..sort((a, b) => a.analysis.deadline!.compareTo(b.analysis.deadline!));
    return matching.take(limit).toList();
  }

  Future<int> count() async {
    try {
      final db = await _db.database;
      final rows = await db.rawQuery('SELECT COUNT(*) AS n FROM $_table');
      return Sqflite.firstIntValue(rows) ?? 0;
    } catch (e) {
      debugPrint('[EmailLocalStore] count failed: $e');
      return 0;
    }
  }

  /// True when there is nothing cached yet — the caller must not present an
  /// empty local result as "you have no email".
  Future<bool> get isEmpty async => (await count()) == 0;

  // ------------------------------------------------------------------ meta

  Future<String?> getMeta(String key) async {
    try {
      final db = await _db.database;
      final rows = await db.query(
        'meta',
        columns: const ['value'],
        where: 'key = ?',
        whereArgs: [key],
        limit: 1,
      );
      return rows.isEmpty ? null : rows.first['value'] as String?;
    } catch (e) {
      debugPrint('[EmailLocalStore] getMeta failed: $e');
      return null;
    }
  }

  Future<void> setMeta(String key, String value) async {
    try {
      final db = await _db.database;
      await db.insert(
        'meta',
        {'key': key, 'value': value},
        conflictAlgorithm: ConflictAlgorithm.replace,
      );
    } catch (e) {
      debugPrint('[EmailLocalStore] setMeta failed: $e');
    }
  }

  Future<void> wipe() => _db.wipe();

  // ------------------------------------------------------------- internals

  Map<String, Object?> _toRow(Email e, int now) => {
        'id': e.id,
        'received_at': e.receivedAt.millisecondsSinceEpoch,
        'primary_category': e.primaryCategory.wire.toLowerCase(),
        'priority': e.analysis.priority.name.toLowerCase(),
        'action_required': e.analysis.actionRequired ? 1 : 0,
        'is_viewed': e.userState.isViewed ? 1 : 0,
        'is_completed': e.userState.isCompleted ? 1 : 0,
        // Denormalised so the attention feed is one indexed query. Recomputed
        // on every write, and `isActive` is time-dependent only through
        // snoozing, which `snoozed_until` lets the caller re-check.
        'is_active': e.isActive ? 1 : 0,
        'snoozed_until': e.userState.snoozedUntil?.millisecondsSinceEpoch,
        'payload': jsonEncode(e.toJson()),
        'updated_at': now,
      };

  /// Decodes rows, skipping any single corrupt payload rather than failing the
  /// whole read — one bad row must not blank the inbox.
  List<Email> _decodeAll(List<Map<String, Object?>> rows) {
    final out = <Email>[];
    for (final row in rows) {
      try {
        final raw = row['payload'] as String?;
        if (raw == null || raw.isEmpty) continue;
        out.add(Email.fromJson(jsonDecode(raw) as Map<String, dynamic>));
      } catch (e) {
        debugPrint('[EmailLocalStore] skipping corrupt row: $e');
      }
    }
    return out;
  }
}
