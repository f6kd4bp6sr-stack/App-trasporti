/* tra il motore e le carte: chi gioca. In Family lo dice il profilo; qui c'è una persona sola, col nome scelto nelle Impostazioni */
if (window.FM) { FM.io = () => "s"; FM.nome = () => { try { return (localStorage.getItem("carte-app-nome") || "").trim().slice(0, 14) || "Io"; } catch (e) { return "Io"; } }; }
