const { app, BrowserWindow, shell, ipcMain } = require("electron");
const path = require("path");
const fs = require("fs");

let mainWindow = null;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 800,
    minWidth: 800,
    minHeight: 600,
    show: false,
    icon: path.join(__dirname, "assets", "icon.png"),
    title: "Jarvis - Your Personal AI Companion",
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, "preload.js"),
      webgl2: true,
    },
  });

  // Load the Jarvis app from the local file system
  const jarvisPath = path.join(__dirname, "jarvis");
  const indexPath = path.join(jarvisPath, "index.html");

  if (fs.existsSync(indexPath)) {
    mainWindow.loadFile(indexPath);
    console.log("Jarvis app loaded from local file system");
  } else {
    const sourcePath = path.join(__dirname, "..", "src", "app", "jarvis", "index.html");
    if (fs.existsSync(sourcePath)) {
      mainWindow.loadURL("file://" + sourcePath);
      console.log("Jarvis app loaded from source");
    } else {
      mainWindow.loadURL("data:text/html,<h1>Jarvis Desktop is not built yet</h1><p>Run <code>npm run build</code> to build the app</p>");
    }
  }

  if (process.env.NODE_ENV === "development") {
    mainWindow.webContents.openDevTools();
  }

  mainWindow.on("closed", () => {
    mainWindow = null;
  });

  mainWindow.on("ready-to-show", () => {
    if (process.platform !== "darwin") {
      mainWindow.show();
    }
  });

  mainWindow.webContents.setWindowOpenHandler((details) => {
    shell.openExternal(details.url);
    return { action: "deny" };
  });
}

app.whenReady().then(() => {
  createWindow();

  app.on("activate", () => {
    if (mainWindow === null) {
      createWindow();
    }
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});

app.on("open-url", (event, url) => {
  event.preventDefault();
  console.log("Open URL:", url);
});

ipcMain.on("jarvis:get-settings", (event) => {
  event.reply("jarvis:settings", {
    name: "JONSKY",
    theme: "system",
    petEnabled: false,
    petWakeWord: "Hey Jarvis",
    petResponseStyle: "friendly",
    petVoice: "en-US-SteffanDivineNeural",
  });
});

ipcMain.on("jarvis:save-settings", (event, settings) => {
  console.log("Settings saved:", settings);
  event.reply("jarvis:settings-saved", { success: true });
});

ipcMain.on("jarvis:menu-click", (event, menu) => {
  switch (menu) {
    case "new-chat":
      break;
    case "settings":
      break;
    case "close":
      app.quit();
      break;
  }
});

const { globalShortcut } = require("electron");
globalShortcut.register("CommandOrControl+N", () => {
  if (mainWindow) {
    mainWindow.webContents.send("jarvis:menu-click", { menu: "new-chat" });
  }
});

app.on("browser-window-created", (event, window) => {
  window.webContents.on("did-fail-load", (event, errorCode, errorDescription, validatedURL) => {
    console.error("Failed to load:", validatedURL, errorCode, errorDescription);
  });
});
