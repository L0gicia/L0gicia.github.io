/*
 * Responsive navigation controls
 *
 * Navigation destinations stay in the document and CSS selects the layout at
 * a fixed breakpoint. Do not move links based on post-paint width measurements:
 * fractional rounding and restored pages can leave destinations stranded.
 */
(function ($) {
  var $button = $('#site-nav-toggle');
  var $mobileLinks = $('#site-nav-mobile-links');
  var menuLayout = window.matchMedia('(max-width: 1200px)');

  function compactLayout() {
    return menuLayout.matches || $('#site-nav').hasClass('greedy-nav--compact');
  }

  function setMenuOpen(open) {
    var expanded = compactLayout() && open;
    $mobileLinks.toggleClass('hidden', !expanded);
    $mobileLinks.attr('aria-hidden', String(!expanded));
    $button.toggleClass('close', expanded);
    $button.attr('aria-expanded', String(expanded));
    $button.attr('aria-label', expanded ? 'Close navigation menu' : 'Open navigation menu');
  }

  $button.on('click', function () {
    setMenuOpen($mobileLinks.hasClass('hidden'));
  });

  $mobileLinks.on('click', 'a', function () {
    setMenuOpen(false);
  });

  $(document).on('keydown', function (event) {
    if (event.key === 'Escape' && !$mobileLinks.hasClass('hidden')) {
      setMenuOpen(false);
      $button.trigger('focus');
    }
  });

  // Close the disclosure if a browser restores a page from its back/forward cache
  // or changes between the inline and compact CSS layouts.
  window.addEventListener('pageshow', function () { setMenuOpen(false); });
  if (typeof menuLayout.addEventListener === 'function') {
    menuLayout.addEventListener('change', function () { setMenuOpen(false); });
  } else if (typeof menuLayout.addListener === 'function') {
    menuLayout.addListener(function () { setMenuOpen(false); });
  }

  setMenuOpen(false);
})(jQuery);
