import 'dart:io';

import 'package:material_ui/material_ui.dart';
import 'package:path_provider/path_provider.dart';

import 'core/vault.dart';
import 'ui/common.dart';
import 'ui/files.dart';
import 'ui/hide.dart';
import 'ui/keys.dart';
import 'ui/lock.dart';
import 'ui/photos.dart';
import 'ui/restore.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final dir = await getApplicationSupportDirectory();
  runApp(EncryptraApp(vault: Vault(File('${dir.path}/keys.vault'))));
}

class EncryptraApp extends StatefulWidget {
  final Vault vault;
  const EncryptraApp({super.key, required this.vault});
  @override
  State<EncryptraApp> createState() => _EncryptraAppState();
}

class _EncryptraAppState extends State<EncryptraApp> {
  late final AppLifecycleListener _life;
  DateTime? _leftAt;
  int _tab = 0;
  bool _lockedByHand = false;

  @override
  void initState() {
    super.initState();
    // Lock when the app has been away longer than the vault's lock time (10 minutes unless changed).
    _life = AppLifecycleListener(
      onHide: () => _leftAt = DateTime.now(),
      onShow: () {
        final minutes = widget.vault.settings['lock_minutes'] as int? ?? 10;
        final away = _leftAt == null ? Duration.zero : DateTime.now().difference(_leftAt!);
        if (widget.vault.unlocked && minutes > 0 && away.inMinutes >= minutes) _lock(byHand: false);
      },
    );
  }

  @override
  void dispose() {
    _life.dispose();
    super.dispose();
  }

  void _lock({bool byHand = true}) => setState(() {
        widget.vault.lock();
        _lockedByHand = byHand;
      });

  void _unlocked() {
    final gone = widget.vault.purgeExpired();
    setState(() {});
    if (gone.isNotEmpty) {
      _messenger.currentState?.showSnackBar(SnackBar(content: Text('${gone.length} expired keys were deleted.')));
    }
  }

  final _messenger = GlobalKey<ScaffoldMessengerState>();

  @override
  Widget build(BuildContext context) {
    final v = widget.vault;
    final screens = [
      HideScreen(vault: v),
      RestoreScreen(vault: v),
      FilesScreen(vault: v),
      const PhotosScreen(),
      KeysScreen(vault: v, onLock: _lock),
    ];
    return MaterialApp(
      title: 'Encryptra',
      scaffoldMessengerKey: _messenger,
      theme: theme(Brightness.light),
      darkTheme: theme(Brightness.dark),
      debugShowCheckedModeBanner: false,
      home: !v.unlocked
          ? LockScreen(vault: v, onUnlocked: _unlocked, askFaceFirst: !_lockedByHand)
          : Scaffold(
              body: SafeArea(child: IndexedStack(index: _tab, children: screens)),
              bottomNavigationBar: NavigationBar(
                selectedIndex: _tab,
                onDestinationSelected: (i) => setState(() => _tab = i),
                destinations: const [
                  NavigationDestination(icon: Icon(Icons.visibility_off_outlined), label: 'Hide'),
                  NavigationDestination(icon: Icon(Icons.undo), label: 'Restore'),
                  NavigationDestination(icon: Icon(Icons.lock_outline), label: 'Files'),
                  NavigationDestination(icon: Icon(Icons.photo_outlined), label: 'Photos'),
                  NavigationDestination(icon: Icon(Icons.key_outlined), label: 'Keys'),
                ],
              ),
            ),
    );
  }
}
