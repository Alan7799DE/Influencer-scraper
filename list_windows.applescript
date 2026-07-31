-- Lista las ventanas abiertas de Google Chrome con metadatos utiles
-- para que la usuaria pueda identificar cual quiere procesar.
-- Salida: una linea por ventana, campos separados por TAB:
--   indice <TAB> totalPestanas <TAB> pestanasInstagram <TAB> tituloPestanaActiva

tell application "Google Chrome"
	set salida to ""
	set winIndex to 0
	repeat with w in windows
		set winIndex to winIndex + 1
		set totalTabs to count of tabs of w
		set igCount to 0
		repeat with t in tabs of w
			try
				if (URL of t) contains "instagram.com" then set igCount to igCount + 1
			end try
		end repeat
		set activeTitle to ""
		try
			set activeTitle to title of active tab of w
		end try
		set salida to salida & winIndex & tab & totalTabs & tab & igCount & tab & activeTitle & linefeed
	end repeat
	return salida
end tell
