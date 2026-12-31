// Frappe's Discard reloads /new; send the person back to the cinema instead
document.addEventListener("click", (e) => {
	if (e.target.closest(".discard-btn")) {
		e.preventDefault();
		e.stopImmediatePropagation();
		window.location.href = "/cinema";
	}
}, true);
