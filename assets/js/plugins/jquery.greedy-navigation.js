/*
* Greedy Navigation
*
* http://codepen.io/lukejacksonn/pen/PwmwWV
*
*/

var $nav = $('#site-nav');
var $btn = $('#site-nav-toggle');
var $vlinks = $('#site-nav .visible-links');
var $hlinks = $('#site-nav-hidden-links');
var $toolbar = $('#masthead-toolbar');

var breaks = [];

function availableNavSpace() {
  // Reserve the flex toolbar before deciding which navigation links fit.
  var toolbarWidth = $toolbar.outerWidth(true) || 0;
  var navGap = parseFloat(window.getComputedStyle($nav[0]).columnGap) || 0;
  var navWidth = $nav.width() - toolbarWidth - navGap;
  return Math.max(0, Math.min($vlinks.width(), navWidth));
}

function visibleLinkContentWidth() {
  return $vlinks[0] ? $vlinks[0].scrollWidth : 0;
}

function setMenuOpen(open) {
  $hlinks.toggleClass('hidden', !open);
  $hlinks.attr('aria-hidden', String(!open));
  $btn.toggleClass('close', open);
  $btn.attr('aria-expanded', String(open));
  $btn.attr('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
}

function updateNav() {
  var availableSpace = availableNavSpace();

  // Move lowest-priority navigation links into the toolbar dropdown.
  if (visibleLinkContentWidth() > availableSpace) {
    while (visibleLinkContentWidth() > availableNavSpace() && $vlinks.children("*:not(.persist)").length > 0) {
      breaks.push(visibleLinkContentWidth());
      $vlinks.children("*:not(.persist)").last().prependTo($hlinks);
      $btn.removeClass('hidden');
    }
  } else {
    // Restore links as the available space grows after a resize/orientation change.
    while (breaks.length > 0 && availableNavSpace() > breaks[breaks.length - 1]) {
      $hlinks.children().first().appendTo($vlinks);
      breaks.pop();
    }

    if (breaks.length < 1) {
      $btn.addClass('hidden');
      setMenuOpen(false);
    }
  }

  $btn.attr('count', breaks.length);

  // Recompute the content offset when navigation wraps or the viewport changes.
  var mastheadHeight = $('.masthead').height();
  $('body').css('padding-top', mastheadHeight + 'px');
  if ($('.author__urls-wrapper button').is(':visible')) {
    $('.sidebar').css('padding-top', '');
  } else {
    $('.sidebar').css('padding-top', mastheadHeight + 'px');
  }
}

$(window).on('resize', updateNav);
if (screen.orientation && typeof screen.orientation.addEventListener === 'function') {
  screen.orientation.addEventListener('change', updateNav);
}

$btn.on('click', function () {
  setMenuOpen($hlinks.hasClass('hidden'));
});

$hlinks.on('click', 'a', function () {
  setMenuOpen(false);
});

$(document).on('keydown', function (event) {
  if (event.key === 'Escape' && !$hlinks.hasClass('hidden')) {
    setMenuOpen(false);
    $btn.trigger('focus');
  }
});

updateNav();
