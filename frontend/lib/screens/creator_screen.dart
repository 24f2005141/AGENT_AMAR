import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';

import '../theme/app_theme.dart';
import '../theme/responsive.dart';
import '../widgets/sorted_sticker.dart';

class CreatorScreen extends StatelessWidget {
  const CreatorScreen({super.key});

  static const email = 'buildbymir@gmail.com';

  Future<void> _emailCreator(BuildContext context) async {
    try {
      if (await launchUrl(Uri(scheme: 'mailto', path: email))) return;
    } catch (_) {
      // Keep the address available to copy if the device has no mail handler.
    }
    if (context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text(
            'Could not open a mail app. Copy the email address instead.',
          ),
        ),
      );
    }
  }

  Future<void> _copyEmail(BuildContext context) async {
    var message = 'Email address copied.';
    try {
      await Clipboard.setData(const ClipboardData(text: email));
    } catch (_) {
      message = 'Could not copy the address. You can select it on this page.';
    }
    if (context.mounted) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text(message)));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Creator')),
      body: SafeArea(
        top: false,
        child: ReadableWidth(
          maxWidth: 520,
          child: ListView(
            padding: const EdgeInsets.all(20),
            children: [
              Container(
                padding: const EdgeInsets.all(24),
                decoration: BoxDecoration(
                  gradient: AppGradients.featuredCard,
                  border: Border.all(color: AppColors.borderHighlight),
                  borderRadius: BorderRadius.circular(24),
                ),
                child: Column(
                  children: [
                    const SortedSticker(StickerArt.inbox, size: 132),
                    Text(
                      'Creator of Sorted',
                      textAlign: TextAlign.center,
                      style: AppTheme.brandTitle(fontSize: 26),
                    ),
                    const SizedBox(height: 12),
                    SelectableText(
                      email,
                      textAlign: TextAlign.center,
                      style: AppTheme.body(color: AppColors.textSecondary),
                    ),
                    const SizedBox(height: 20),
                    Wrap(
                      alignment: WrapAlignment.center,
                      spacing: 8,
                      runSpacing: 8,
                      children: [
                        FilledButton.icon(
                          onPressed: () => _emailCreator(context),
                          icon: const Icon(Icons.mail_outline_rounded),
                          label: const Text('Email creator'),
                        ),
                        OutlinedButton.icon(
                          onPressed: () => _copyEmail(context),
                          icon: const Icon(Icons.copy_rounded),
                          label: const Text('Copy email'),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
