// Set the locale before paint, including when the page is opened from disk.
;(() => {
  let value = new URLSearchParams(location.search).get('lang')
  try { value ||= localStorage.lang } catch {}
  document.documentElement.lang = value === 'vi' ? 'vi' : 'en'
})()
