# BioScan AI Frontend

Flutter mobile application for scanning and analyzing food products.

## Setup

```bash
# Install Flutter dependencies
flutter pub get

# Copy environment template
cp .env.example .env

# Run code generation for models
flutter pub run build_runner build --delete-conflicting-outputs
```

## Running

```bash
# List connected devices
flutter devices

# Run on device/emulator
flutter run
```

## Project Structure

```
lib/
├── config/          # App configuration
│   ├── constants.dart
│   └── theme.dart
├── models/          # Data models
│   └── scan_result.dart
├── services/        # Business logic
│   ├── api_service.dart
│   └── scan_service.dart
├── presentation/    # UI layer
│   ├── screens/
│   │   ├── home_screen.dart
│   │   ├── scan_screen.dart
│   │   ├── results_screen.dart
│   │   ├── profile_screen.dart
│   │   └── onboarding_screen.dart
│   └── widgets/
│       ├── body_map_widget.dart
│       ├── impact_score_gauge.dart
│       ├── alert_card.dart
│       └── glucose_curve_chart.dart
└── main.dart        # App entry point
```

## Features

- **Camera Integration**: Real-time OCR with ML Kit
- **Barcode Scanning**: Quick product lookup
- **Body Map Visualization**: Interactive health impact display
- **Health Profile**: Personalized alerts and recommendations
- **Offline Support**: Cached scan history

## Assets

Place assets in the `assets/` directory:
- `images/` - Product images, backgrounds
- `icons/` - Custom icons
- `animations/` - Lottie animations
- `svg/` - SVG graphics
- `fonts/` - Custom fonts (Poppins)

## Testing

```bash
flutter test
```

## Building

```bash
# Android APK
flutter build apk --release

# iOS IPA
flutter build ios --release
```
