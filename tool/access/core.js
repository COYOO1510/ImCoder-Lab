// Shared by the unlock page and its scoped asset worker.
async function readEncrypted(root, path, key) {
  const aad = new TextEncoder().encode(path)
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', aad))
  const id = Array.from(hash, n => n.toString(16).padStart(2, '0')).join('')
  const response = await fetch(new URL('_access/' + id + '.bin', root), {cache: 'no-store'})
  if (!response.ok) throw Error('资源加载失败，请刷新后重试。')
  const bytes = new Uint8Array(await response.arrayBuffer())
  return crypto.subtle.decrypt({name: 'AES-GCM', iv: bytes.slice(0, 12), additionalData: aad}, key, bytes.slice(12))
}
