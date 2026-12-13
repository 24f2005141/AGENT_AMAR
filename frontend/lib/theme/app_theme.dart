import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

class AppColors {
  static Color tintedSurface(Color accent) =>
      Color.alphaBlend(accent.withValues(alpha: 0.12), surface);

  // Brand Palette
  static const Color primaryNavy = Color(0xFF26223A);
  static const Color secondarySurface = Color(0xFF302A45);
  static const Color mutedSlate = Color(0xFF544B69);
  static const Color warmBeige = Color(0xFFD8CCFF);
  static const Color warmBeigeLight = Color(0xFFEEE7FF);
  
  // Background & Surfaces
  static const Color background = Color(0xFF111019);
  static const Color surface = Color(0xFF181722);
  static const Color surfaceCard = Color(0xFF1E1C2B);
  static const Color surfaceElevated = Color(0xFF282537);
  static const Color border = Color(0x7463597A);
  static const Color borderLight = Color(0x4463597A);
  static const Color borderHighlight = Color(0x2BFFFFFF);

  // Status & Priority Colors
  static const Color critical = Color(0xFFFF5C5C);
  static const Color high = Color(0xFFFF8E53);
  static const Color medium = Color(0xFFF6C90E);
  static const Color low = Color(0xFF7A9BB8);
  static const Color success = Color(0xFF38D39F);
  static const Color info = Color(0xFF64B5F6);

  // Luminous Accents & Ambient Glows
  static const Color electricCyan = Color(0xFF00E5FF);
  static const Color electricViolet = Color(0xFF8B5CF6);
  static const Color neonAmber = Color(0xFFF59E0B);
  static const Color accentGlow = Color(0x26D8CCFF);
  static const Color criticalGlow = Color(0x33FF5C5C);

  // Text Colors
  static const Color textPrimary = Color(0xFFF7F4FC);
  static const Color textSecondary = Color(0xFFC1B9D0);
  static const Color textMuted = Color(0xFFA298B3);
  static const Color textDark = Color(0xFF111019);
}

class AppGradients {
  static const LinearGradient card = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFF242136), Color(0xFF1B1927)],
  );

  static const LinearGradient criticalCard = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFF31202C), Color(0xFF201C29)],
  );

  static const LinearGradient featuredCard = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFF342B4F), Color(0xFF201C31)],
  );

  static const LinearGradient warmBeigeButton = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFFEFE7FF), Color(0xFFCBB7FC)],
  );

  static const LinearGradient specularBorder = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0x33FFFFFF), Color(0x08FFFFFF)],
  );
}

enum DeadlineUrgency {
  imminent('Due soon', Color(0xFFFF7A85)),
  today('Due within 24h', Color(0xFFFFD166)),
  upcoming('Upcoming', Color(0xFF63E6B5)),
  expired('Expired', Color(0xFFABB0C0));

  const DeadlineUrgency(this.label, this.color);

  final String label;
  final Color color;

  static DeadlineUrgency fromRemaining(Duration remaining) {
    if (remaining <= Duration.zero) return expired;
    if (remaining <= const Duration(hours: 1)) return imminent;
    if (remaining <= const Duration(hours: 24)) return today;
    return upcoming;
  }

  Color get surface => Color.alphaBlend(
        color.withValues(alpha: 0.09), AppColors.surfaceCard,
      );
}

class AppTheme {
  static ThemeData get darkTheme {
    return ThemeData(
      useMaterial3: true,
      brightness: Brightness.dark,
      scaffoldBackgroundColor: AppColors.background,
      primaryColor: AppColors.warmBeige,
      textTheme: GoogleFonts.manropeTextTheme(ThemeData.dark().textTheme),
      colorScheme: const ColorScheme.dark(
        primary: AppColors.warmBeige,
        onPrimary: AppColors.textDark,
        secondary: AppColors.secondarySurface,
        onSecondary: AppColors.textPrimary,
        surface: AppColors.surface,
        onSurface: AppColors.textPrimary,
        error: AppColors.critical,
        onError: AppColors.textPrimary,
      ),
      cardTheme: CardThemeData(
        color: AppColors.surfaceCard,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: const BorderSide(color: AppColors.border, width: 1),
        ),
      ),
      appBarTheme: AppBarTheme(
        backgroundColor: AppColors.background,
        elevation: 0,
        centerTitle: false,
        titleTextStyle: GoogleFonts.spaceGrotesk(
          fontSize: 20,
          fontWeight: FontWeight.w700,
          color: AppColors.textPrimary,
        ),
        iconTheme: const IconThemeData(color: AppColors.textPrimary),
      ),
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: AppColors.surface,
        surfaceTintColor: Colors.transparent,
        indicatorColor: AppColors.warmBeige.withValues(alpha: 0.17),
        iconTheme: WidgetStateProperty.resolveWith((states) => IconThemeData(
          color: states.contains(WidgetState.selected)
              ? AppColors.warmBeige
              : AppColors.textMuted,
        )),
        labelTextStyle: WidgetStateProperty.resolveWith((states) => AppTheme.label(
          fontSize: 11,
          letterSpacing: 0,
          color: states.contains(WidgetState.selected)
              ? AppColors.warmBeige
              : AppColors.textMuted,
        )),
      ),
      bottomNavigationBarTheme: const BottomNavigationBarThemeData(
        backgroundColor: Color(0xF0181722),
        selectedItemColor: AppColors.warmBeige,
        unselectedItemColor: AppColors.textMuted,
        type: BottomNavigationBarType.fixed,
        elevation: 10,
      ),
      dialogTheme: DialogThemeData(
        backgroundColor: AppColors.surface,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(20),
          side: const BorderSide(color: AppColors.border, width: 1),
        ),
      ),
      bottomSheetTheme: const BottomSheetThemeData(
        backgroundColor: AppColors.surface,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
          side: BorderSide(color: AppColors.border, width: 1),
        ),
      ),
    );
  }

  // Typography Getters
  static TextStyle brandTitle({double fontSize = 24, FontWeight fontWeight = FontWeight.w800, Color color = AppColors.textPrimary}) {
    return GoogleFonts.spaceGrotesk(
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color,
      letterSpacing: -0.5,
    );
  }

  static TextStyle heading({double fontSize = 18, FontWeight fontWeight = FontWeight.w700, Color color = AppColors.textPrimary}) {
    return GoogleFonts.spaceGrotesk(
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color,
      letterSpacing: -0.3,
    );
  }

  static TextStyle body({double fontSize = 14, FontWeight fontWeight = FontWeight.w400, Color color = AppColors.textPrimary, double? height}) {
    return GoogleFonts.manrope(
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color,
      height: height,
    );
  }

  static TextStyle bodyMedium({double fontSize = 13, FontWeight fontWeight = FontWeight.w500, Color color = AppColors.textSecondary}) {
    return GoogleFonts.manrope(
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color,
    );
  }

  static TextStyle label({double fontSize = 11, FontWeight fontWeight = FontWeight.w600, Color color = AppColors.textSecondary, double letterSpacing = 0.5}) {
    return GoogleFonts.manrope(
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color,
      letterSpacing: letterSpacing,
    );
  }

  static TextStyle mono({double fontSize = 12, FontWeight fontWeight = FontWeight.w600, Color color = AppColors.textPrimary}) {
    return GoogleFonts.jetBrainsMono(
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color,
    );
  }

  static TextStyle countdown({double fontSize = 14, FontWeight fontWeight = FontWeight.w700, Color color = AppColors.critical}) {
    return GoogleFonts.jetBrainsMono(
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color,
      letterSpacing: 0.5,
    );
  }
}
