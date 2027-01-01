window.tm = (s) => String(s || "").replace("https://image.tmdb.org/t/p/", window.IMG || "https://image.tmdb.org/t/p/");
// an image not downloaded yet comes from TMDB until it is
addEventListener("error", (e) => {
	const i = e.target, src = i.tagName === "IMG" && i.getAttribute("src");
	if (src && src.startsWith("/files/tmdb/")) i.src = "https://image.tmdb.org/t/p/" + src.slice(12);
}, true);
