// 1 MB = 1,048,576 bytes, as the API counts the storage limit.
const BYTES_PER_MB = 1024 * 1024;

// One decimal; a few kilobytes still count as 0.1 MB rather than 0.
export function toMegabytes(bytes: number): number {
  if (bytes <= 0) return 0;
  return Math.max(0.1, Math.round((bytes / BYTES_PER_MB) * 10) / 10);
}
