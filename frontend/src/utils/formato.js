// Separa una habilidad faltante en su nombre base y su detalle entre
// paréntesis, ej: "FastAPI (experiencia explícita de 2 años)" ->
// { base: "FastAPI", detalle: "experiencia explícita de 2 años" }
export function separarHabilidad(texto) {
  const match = texto.match(/^(.*?)\s*\((.*?)\)\s*$/)
  if (!match) return { base: texto, detalle: null }
  return { base: match[1].trim(), detalle: match[2].trim() }
}

// Convierte el detalle en un formato corto de "brecha", ej:
// "experiencia explícita de 2 años" -> "-2 años"
// Si no encuentra un número de años, devuelve el detalle tal cual.
export function formatearBrecha(detalle) {
  if (!detalle) return null
  const match = detalle.match(/(\d+)\s*años?/i)
  if (match) return `-${match[1]} años`
  return detalle
}
