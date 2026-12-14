// Script de Google para recibir las fotos de la ESP32 y guardarlas en Drive.
// Pégalo en https://script.google.com (Proyecto nuevo) y publícalo como
// "Aplicación web" (ver README.md).

const CARPETA = 'Fotos cámara orquídeas';  // carpeta de Drive (se crea sola)
const CLAVE   = 'cambia-esta-clave';       // la misma que CLAVE_SCRIPT en secrets.h

function doPost(e) {
  if (!e || !e.parameter || e.parameter.clave !== CLAVE) {
    return ContentService.createTextOutput('error: clave incorrecta');
  }
  const bytes  = Utilities.base64Decode(e.postData.contents);
  const nombre = Utilities.formatDate(new Date(), 'Europe/Madrid', 'yyyy-MM-dd_HH-mm-ss') + '.jpg';
  carpeta_().createFile(Utilities.newBlob(bytes, 'image/jpeg', nombre));
  return ContentService.createTextOutput('ok ' + nombre);
}

function carpeta_() {
  const it = DriveApp.getFoldersByName(CARPETA);
  return it.hasNext() ? it.next() : DriveApp.createFolder(CARPETA);
}

// Ejecuta esta función una vez desde el editor para dar permisos a Drive.
function probarPermisos() {
  Logger.log('Carpeta: ' + carpeta_().getUrl());
}
