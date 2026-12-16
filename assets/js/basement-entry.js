(function () {
  "use strict";
  var trigger = document.getElementById("basement-door");
  var invitation = document.getElementById("basement-invitation");
  var status = document.getElementById("basement-status");
  if (!trigger || !invitation || !status) return;

  var activations = 0;
  var lastActivation = 0;
  trigger.hidden = false;

  function reveal() {
    invitation.hidden = false;
    trigger.setAttribute("aria-expanded", "true");
    status.textContent = "The quiet-corner door is open.";
    invitation.querySelector("a").focus();
  }

  trigger.addEventListener("click", function (event) {
    if (event.detail === 0) {
      reveal();
      return;
    }
    var now = Date.now();
    activations = now - lastActivation <= 1200 ? activations + 1 : 1;
    lastActivation = now;
    if (activations >= 3) {
      reveal();
    } else {
      status.textContent = (3 - activations) + (activations === 2 ? " more click needed." : " more clicks needed.");
    }
  });
}());
