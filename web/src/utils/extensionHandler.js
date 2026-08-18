export function isExtensionInterferenceError(error) {
  return false;
}

export function handleExtensionInterference(error) {
  console.warn('Extension interference detected:', error);
}