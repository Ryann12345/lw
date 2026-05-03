"use strict";
const electron = require("electron");
electron.contextBridge.exposeInMainWorld("electronAPI", {
  selectFiles: () => electron.ipcRenderer.invoke("select-files"),
  readFile: (filePath) => electron.ipcRenderer.invoke("read-file", filePath),
  saveFile: (options) => electron.ipcRenderer.invoke("save-file", options),
  writeFile: (filePath, content) => electron.ipcRenderer.invoke("write-file", filePath, content),
  minimizeWindow: () => electron.ipcRenderer.invoke("minimize-window"),
  maximizeWindow: () => electron.ipcRenderer.invoke("maximize-window"),
  closeWindow: () => electron.ipcRenderer.invoke("close-window")
});
