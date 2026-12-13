import 'package:flutter/material.dart';

import '../services/api_client.dart';
import '../state/auth_controller.dart';

class ConnectionAlertsScreen extends StatefulWidget {
  const ConnectionAlertsScreen({super.key, required this.auth});

  final AuthController auth;

  @override
  State<ConnectionAlertsScreen> createState() => _ConnectionAlertsScreenState();
}

class _ConnectionAlertsScreenState extends State<ConnectionAlertsScreen> {
  late final ApiClient _api;
  late Future<List<dynamic>> _status;
  bool _sending = false;

  @override
  void initState() {
    super.initState();
    _api = ApiClient(
      tokenProvider: () => widget.auth.sessionToken,
      onUnauthorized: widget.auth.onSessionExpired,
      onAuthorized: widget.auth.markReachable,
    );
    _status = _load();
  }

  Future<List<dynamic>> _load() => Future.wait([
    _api.get('/api/v1/auth/google/status'),
    _api.get('/api/v1/gmail/sync/status'),
    _api.get('/api/v1/devices/push-status'),
  ]);

  @override
  void dispose() {
    _api.close();
    super.dispose();
  }

  Future<void> _sendTest() async {
    setState(() => _sending = true);
    var message = 'Could not send a test alert. Try again shortly.';
    try {
      final result = await _api.post('/api/v1/devices/test-alert');
      message = switch (result['status']) {
        'sent' || 'partial' =>
          'Firebase accepted the alert for ${result['sent']} device(s). Check your phone.',
        'no_devices' => 'Open Sorted on your phone and enable notifications.',
        'disabled' => 'The server has not enabled push notifications.',
        _ => message,
      };
    } catch (_) {
      // Keep the retry message for network and server errors.
    }
    if (!mounted) return;
    setState(() => _sending = false);
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text('Connection & alerts'),
      actions: [
        IconButton(
          tooltip: 'Refresh status',
          onPressed: () => setState(() => _status = _load()),
          icon: const Icon(Icons.refresh),
        ),
      ],
    ),
    body: FutureBuilder<List<dynamic>>(
      future: _status,
      builder: (context, snapshot) {
        if (snapshot.connectionState != ConnectionState.done) {
          return const Center(child: CircularProgressIndicator());
        }
        final data = snapshot.data;
        if (data == null) {
          return const Center(child: Text('Could not load connection status.'));
        }
        final gmail = data[0] as Map<String, dynamic>;
        final sync = data[1] as Map<String, dynamic>;
        final push = data[2] as Map<String, dynamic>;
        final gmailStatus = switch ((gmail['connected'], sync['monitoring'])) {
          (true, true) => 'Connected. Monitoring initialized.',
          (true, _) => 'Connected. Waiting for first sync.',
          _ => 'Disconnected. Reconnect in Account.',
        };
        final date = DateTime.tryParse(sync['last_sync_at']?.toString() ?? '');
        final local = date?.toLocal();
        final labels = MaterialLocalizations.of(context);
        final lastSync = local == null
            ? 'No successful sync recorded'
            : '${labels.formatMediumDate(local)} · ${labels.formatTimeOfDay(TimeOfDay.fromDateTime(local))}';
        final configured = push['configured'] == true;
        final devices = push['registered_devices'] as int;
        return ListView(
          padding: const EdgeInsets.all(20),
          children: [
            ListTile(
              leading: const Icon(Icons.mail_outline),
              title: const Text('Gmail monitoring'),
              subtitle: Text(gmailStatus),
            ),
            ListTile(
              leading: const Icon(Icons.history),
              title: const Text('Last successful sync'),
              subtitle: Text(lastSync),
            ),
            ListTile(
              leading: const Icon(Icons.notifications_outlined),
              title: const Text('Background alerts'),
              subtitle: Text(
                configured
                    ? '$devices registered device(s)'
                    : 'Server setup required',
              ),
            ),
            FilledButton.icon(
              onPressed: configured && devices > 0 && !_sending
                  ? _sendTest
                  : null,
              icon: const Icon(Icons.send_outlined),
              label: Text(_sending ? 'Sending…' : 'Send test alert'),
            ),
          ],
        );
      },
    ),
  );
}
