class AppUserDto {
  final int id;
  final String? googleEmail;
  final String? displayName;

  const AppUserDto({
    required this.id,
    this.googleEmail,
    this.displayName,
  });

  factory AppUserDto.fromJson(Map<String, dynamic> json) {
    return AppUserDto(
      id: (json['id'] as num?)?.toInt() ?? 0,
      googleEmail: json['google_email'] as String?,
      displayName: json['display_name'] as String?,
    );
  }

  /// Round-trips through [AppUserDto.fromJson]. The profile is cached on the
  /// device so a cold start with no network can restore the signed-in UI
  /// instead of dropping the user to Login.
  Map<String, dynamic> toJson() => {
        'id': id,
        'google_email': googleEmail,
        'display_name': displayName,
      };

  String get label => (displayName?.isNotEmpty ?? false)
      ? displayName!
      : (googleEmail ?? 'Signed in');
}
