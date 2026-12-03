/**
 * Jarvis Desktop Preload Script
 * Bridge between Node/Electron and the React renderer
 */

const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("jarvis", {
  getSettings: () => ipcRenderer.invoke("jarvis:get-settings"),
  saveSettings: (settings) => ipcRenderer.invoke("jarvis:save-settings", settings),
  onMenuClick: (callback) => {
    ipcRenderer.on("jarvis:menu-click", (event, data) => {
      callback(data);
    });
  },
  sendMenuClick: (menu) => {
    ipcRenderer.send("jarvis:menu-click", menu);
  },
  openExternal: (url) => {
    shell.openExternal(url);
  },
  isReady: () => {
    return true;
  },
  getVersion: () => {
    return "1.0.0";
  },
});
