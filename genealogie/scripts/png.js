// Exporter le dessin en local, sans envoyer les données à un service externe.
document.getElementById('png').addEventListener('click', async () => {
  const svg = document.querySelector('.tree svg').cloneNode(true);
  const width = Number(svg.getAttribute('width'));
  const height = Number(svg.getAttribute('height'));
  const scale = Math.min(2, 16000 / Math.max(width, height), Math.sqrt(32000000 / (width * height)));
  svg.querySelectorAll('.chosen').forEach(box => box.classList.remove('chosen'));
  svg.setAttribute('font-family', 'system-ui, sans-serif');
  svg.setAttribute('width', Math.ceil(width * scale));
  svg.setAttribute('height', Math.ceil(height * scale));
  const canvas = document.createElement('canvas');
  canvas.width = Math.ceil(width * scale);
  canvas.height = Math.ceil(height * scale);
  const context = canvas.getContext('2d');
  context.fillStyle = '#FCFBF8';
  context.fillRect(0, 0, canvas.width, canvas.height);
  const data = new XMLSerializer().serializeToString(svg);
  const url = URL.createObjectURL(new Blob([data], {type: 'image/svg+xml;charset=utf-8'}));
  try {
    const image = new Image();
    image.src = url;
    await image.decode();
    context.drawImage(image, 0, 0, canvas.width, canvas.height);
    const png = await new Promise(resolve => canvas.toBlob(resolve, 'image/png'));
    if (!png) throw new Error('PNG');
    const link = document.createElement('a');
    link.href = URL.createObjectURL(png);
    link.download = svg.querySelector('.box') ? 'arbre.png' : 'roue.png';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  } catch {
    alert('Export impossible. Essayez de replier quelques branches ou d’utiliser un autre navigateur.');
  } finally {
    URL.revokeObjectURL(url);
  }
});
