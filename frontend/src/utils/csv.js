function escaparCampo(valor) {
  return `"${String(valor).replace(/"/g, '""')}"`
}

export function descargarCSV(encabezados, filas, nombreArchivo) {
  const contenido = [encabezados, ...filas]
    .map((fila) => fila.map(escaparCampo).join(','))
    .join('\r\n')

  const blob = new Blob(['\ufeff' + contenido], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const enlace = document.createElement('a')
  enlace.href = url
  enlace.download = nombreArchivo
  document.body.appendChild(enlace)
  enlace.click()
  document.body.removeChild(enlace)
  URL.revokeObjectURL(url)
}

function habilidadesTexto(candidato, campo, locale) {
  const lista = candidato[campo][locale] || candidato[campo].es
  return lista.join('; ')
}

export function filaCandidatoCSV(c, locale, incluirPuesto = false) {
  const base = [
    c.nombre,
    c.correo || '',
    c.telefono || '',
    c.enlace || '',
    c.puntuacion,
    c.cobertura,
    habilidadesTexto(c, 'habilidades_detectadas', locale),
    habilidadesTexto(c, 'habilidades_faltantes', locale),
    c.prometedor ? 'Si' : 'No',
  ]
  if (incluirPuesto) base.push(c.puestoTitulo || '')
  return base
}

export function encabezadosCSV(incluirPuesto = false) {
  const base = [
    'Nombre', 'Correo', 'Telefono', 'Enlace',
    'Puntuacion', 'Cobertura %',
    'Habilidades detectadas', 'Habilidades faltantes', 'Prometedor',
  ]
  if (incluirPuesto) base.push('Puesto')
  return base
}
