// Desktop shell for the web build (Windows, Linux/Steam Deck, macOS). Serves ./game from a private scheme: no network access.
const { app, BrowserWindow, protocol, net, ipcMain, session } = require('electron');
const path = require('path');
const { pathToFileURL } = require('url');

const ROOT = path.join(__dirname, 'game');
protocol.registerSchemesAsPrivileged([{ scheme: 'brasslight', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true } }]);
if (!app.requestSingleInstanceLock()) app.quit();

app.whenReady().then(() => {
  protocol.handle('brasslight', request => {
    const file = path.normalize(path.join(ROOT, decodeURIComponent(new URL(request.url).pathname)));
    if (file !== ROOT && !file.startsWith(ROOT + path.sep)) return new Response('', { status: 403 });
    return net.fetch(pathToFileURL(file === ROOT || file.endsWith(path.sep) ? path.join(ROOT, 'index.html') : file).toString());
  });
  // The game is fully offline: refuse everything that is not one of its own files.
  session.defaultSession.webRequest.onBeforeRequest((d, done) => done({ cancel: !/^(brasslight|file|devtools|blob|data):/.test(d.url) }));
  session.defaultSession.setPermissionRequestHandler((_, name, done) => done(name === 'fullscreen'));

  const windowed = process.argv.includes('--windowed');
  const win = new BrowserWindow({
    width: 1280, height: 720, minWidth: 800, minHeight: 450, fullscreen: !windowed, backgroundColor: '#0b2524', autoHideMenuBar: true, icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: true, autoplayPolicy: 'no-user-gesture-required' },
  });
  win.removeMenu();
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  win.webContents.on('will-navigate', e => e.preventDefault());
  win.webContents.on('before-input-event', (e, k) => { if (k.type === 'keyDown' && (k.key === 'F11' || (k.key === 'Enter' && k.alt))) { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); } });
  win.loadURL('brasslight://app/index.html');
  // --selftest=<png>: CI start check. Fails unless the title screen appears without script errors.
  const test = process.argv.find(a => a.startsWith('--selftest='));
  if (test) {
    const errors = [];
    win.webContents.on('console-message', (_, level, text) => { if (level >= 3) errors.push(text); });
    setTimeout(async () => {
      const state = await win.webContents.executeJavaScript('window.game && game.state').catch(e => e.message);
      require('fs').writeFileSync(test.slice(11), (await win.webContents.capturePage()).toPNG());
      console.log('selftest', state, errors.join(' | '));
      app.exit(state === 'title' && !errors.length ? 0 : 1);
    }, 25000);
  }
});
ipcMain.on('quit', () => app.quit());
app.on('window-all-closed', () => app.quit());
