/* Anti-framing: GitHub Pages cannot send X-Frame-Options, so a page that finds itself inside another site's frame breaks out of it. */
if (window.top !== window.self) { try { window.top.location = window.self.location; } catch (e) { document.documentElement.style.display = 'none'; } }
