-- Extrae contenido de las pestanas de Instagram de UNA ventana de Chrome.
-- Uso:  osascript extract_window.applescript <indiceVentana>
--
-- Solo ejecuta JavaScript en pestanas cuya URL contiene instagram.com
-- (no toca ninguna otra pestana del usuario). Por cada una devuelve un
-- registro en base64 (JSON: url, title, og_desc, header_text), uno por linea.
--
-- Requiere activar en Chrome:  View > Developer > Allow JavaScript from Apple Events

on run argv
	set winIndex to (item 1 of argv) as integer

	set jsCode to "(function(){try{function meta(p){var m=document.querySelector('meta[property=\"'+p+'\"]');return m?m.content:'';}var header=document.querySelector('header');var main=document.querySelector('main');var obj={url:location.href,title:document.title,og_desc:meta('og:description'),header_text:header?header.innerText.slice(0,3000):(main?main.innerText.slice(0,3000):'')};return btoa(unescape(encodeURIComponent(JSON.stringify(obj))));}catch(e){return '';}})()"

	tell application "Google Chrome"
		set w to window winIndex
		set salida to ""
		repeat with t in tabs of w
			set u to ""
			try
				set u to URL of t
			end try
			if u contains "instagram.com" then
				set res to ""
				try
					set res to execute t javascript jsCode
				on error
					set res to ""
				end try
				if res is not "" then set salida to salida & res & linefeed
			end if
		end repeat
		return salida
	end tell
end run
