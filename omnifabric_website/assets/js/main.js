// OmniFabric website — minimal front-end behaviour.
window.OmniFabric = (function () {
  "use strict";

  function init() {
    var yearEl = document.getElementById("year");
    if (yearEl) yearEl.textContent = new Date().getFullYear();
  }

  function handleContact(event) {
    event.preventDefault();
    var form = event.target;
    var email = form.email.value.trim();
    var msg = document.getElementById("form-msg");
    if (!email) return false;
    // Placeholder: wire this up to a real backend / form service later.
    msg.textContent = "Thanks! We'll reach out at " + email + ".";
    form.reset();
    return false;
  }

  document.addEventListener("DOMContentLoaded", init);

  return { handleContact: handleContact };
})();
