// Feature-detect emoji capability; fallback to star boundary with no infill if unavailable
document.addEventListener('DOMContentLoaded', () => {
  const probe = document.createElement('canvas');
  let hasEmoji = true;
  try {
    const ctx = probe.getContext('2d');
    if (ctx) {
      ctx.fillStyle = '#000';
      ctx.textBaseline = 'top';
      ctx.font = '32px Arial';
      ctx.fillText('🙂', 0, 0);
      const data = ctx.getImageData(0, 0, 32, 32).data;
      // If blank, emoji didn't render
      let nonZero = 0;
      for (let i = 0; i < data.length; i += 4) {
        if (data[i + 3] > 0) nonZero++;
      }
      if (nonZero === 0) hasEmoji = false;
    }
  } catch (e) {
    hasEmoji = true;
  }

  if (!hasEmoji) {
    document.querySelectorAll('.rating-group').forEach(el => el.classList.add('no-emoji'));
  }
});
