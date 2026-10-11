import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Where the application session (bearer) token lives on the device.
///
/// The token is a credential, so the real implementation is Keychain / Keystore
/// backed. Tests inject [InMemoryAuthSessionStore].
abstract class AuthSessionStore {
  Future<String?> read();
  Future<void> write(String token);
  Future<void> clear();

  /// The last known user profile, as JSON.
  ///
  /// Not a credential, but it *is* personal data, so it lives beside the token
  /// rather than in plain preferences. Cached so a startup that cannot reach
  /// the backend still renders the signed-in UI from what the device already
  /// knows, instead of bouncing the user to Login.
  Future<String?> readUser();
  Future<void> writeUser(String json);
}

class SecureAuthSessionStore implements AuthSessionStore {
  static const _key = 'agent_amar.session_token';
  static const _userKey = 'agent_amar.cached_user';
  final FlutterSecureStorage _storage;

  SecureAuthSessionStore({FlutterSecureStorage? storage})
      : _storage = storage ??
            const FlutterSecureStorage(
              aOptions: AndroidOptions(encryptedSharedPreferences: true),
            );

  @override
  Future<String?> read() async {
    try {
      return await _storage.read(key: _key);
    } catch (_) {
      return null;
    }
  }

  @override
  Future<void> write(String token) async {
    try {
      await _storage.write(key: _key, value: token);
    } catch (_) {
      // best-effort; the session still works for this app launch
    }
  }

  @override
  Future<String?> readUser() async {
    try {
      return await _storage.read(key: _userKey);
    } catch (_) {
      return null;
    }
  }

  @override
  Future<void> writeUser(String json) async {
    try {
      await _storage.write(key: _userKey, value: json);
    } catch (_) {
      // best-effort; worst case an offline cold start shows no profile name
    }
  }

  /// Clears the cached profile too — a signed-out device must not keep the
  /// previous user's identity on screen.
  @override
  Future<void> clear() async {
    try {
      await _storage.delete(key: _key);
    } catch (_) {}
    try {
      await _storage.delete(key: _userKey);
    } catch (_) {}
  }
}

class InMemoryAuthSessionStore implements AuthSessionStore {
  String? _token;
  String? _user;

  InMemoryAuthSessionStore([this._token]);

  @override
  Future<String?> read() async => _token;

  @override
  Future<void> write(String token) async => _token = token;

  @override
  Future<String?> readUser() async => _user;

  @override
  Future<void> writeUser(String json) async => _user = json;

  @override
  Future<void> clear() async {
    _token = null;
    _user = null;
  }
}
