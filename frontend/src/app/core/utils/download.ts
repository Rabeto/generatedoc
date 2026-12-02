/** Extract the file name from a Content-Disposition header, if any. */
export function filenameFromContentDisposition(header: string | null): string | null {
  if (!header) {
    return null;
  }
  // RFC 5987 form first (filename*=UTF-8''...), then the plain quoted form.
  const encoded = /filename\*=UTF-8''([^;]+)/i.exec(header);
  if (encoded) {
    return decodeURIComponent(encoded[1]);
  }
  const plain = /filename="?([^";]+)"?/i.exec(header);
  return plain ? plain[1] : null;
}

/** Ask the browser to save a Blob under the given name. */
export function saveBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  // Some browsers ignore clicks on links that are not in the document.
  document.body.appendChild(link);
  link.click();
  link.remove();
  // Let the click be processed before releasing the object URL.
  setTimeout(() => URL.revokeObjectURL(url));
}
