import 'package:flutter/material.dart';

enum StickerArt {
  inbox(Alignment.topLeft, Icons.inbox_rounded),
  caughtUp(Alignment.topRight, Icons.task_alt_rounded),
  deadline(Alignment.bottomLeft, Icons.event_rounded),
  reminder(Alignment.bottomRight, Icons.notifications_rounded);

  const StickerArt(this.quadrant, this.fallback);

  final Alignment quadrant;
  final IconData fallback;
}

class SortedSticker extends StatelessWidget {
  const SortedSticker(this.art, {super.key, this.size = 112});

  final StickerArt art;
  final double size;

  @override
  Widget build(BuildContext context) {
    final sticker = SizedBox.square(
      dimension: size,
      child: ClipRect(
        child: OverflowBox(
          alignment: art.quadrant,
          minWidth: size * 2,
          maxWidth: size * 2,
          minHeight: size * 2,
          maxHeight: size * 2,
          child: Image.asset(
            'assets/branding/sorted_stickers.png',
            fit: BoxFit.fill,
            excludeFromSemantics: true,
            errorBuilder: (_, _, _) => Align(
              alignment: art.quadrant,
              child: SizedBox.square(
                dimension: size,
                child: Icon(art.fallback, size: size * 0.5),
              ),
            ),
          ),
        ),
      ),
    );
    return ExcludeSemantics(
      child: IgnorePointer(
        child: MediaQuery.disableAnimationsOf(context)
            ? sticker
            : TweenAnimationBuilder<double>(
                tween: Tween(begin: 0.88, end: 1),
                duration: const Duration(milliseconds: 430),
                curve: Curves.easeOutBack,
                child: sticker,
                builder: (context, value, child) => Transform.scale(
                  scale: value,
                  child: child,
                ),
              ),
      ),
    );
  }
}
