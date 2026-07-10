// ============================================================
// NAVBAR: Hide on scroll down, reveal on scroll up (sticky)
// ============================================================


// ============================================================
// HERO SLIDER: Video + image support, arrows always work
// ============================================================


   (function ($) {
    "use strict";

    /*--- Loader ---*/
    setTimeout(function () {
        $('#loader').removeClass('show');
    }, 1);

    /*--- Sticky Navbar ---*/
    $(window).scroll(function () {
        if ($(this).scrollTop() > 200) {
            $('.navbar').addClass('nav-sticky');
        } else {
            $('.navbar').removeClass('nav-sticky');
        }
    });

    /*--- Back to Top ---*/
    $(window).scroll(function () {
        if ($(this).scrollTop() > 100) {
            $('.back-to-top').fadeIn('slow');
        } else {
            $('.back-to-top').fadeOut('slow');
        }
    });

    $('.back-to-top').click(function () {
        $('html, body').animate({ scrollTop: 0 }, 1500, 'easeInOutExpo');
        return false;
    });

$(".testimonials-carousel").owlCarousel({
    center: true, autoplay: true, dots: true, loop: true,
    responsive: { 0:{items:1}, 576:{items:1}, 768:{items:2}, 992:{items:3} }
});

    /*--- Events Carousel ---*/
    if ($('.events-carousel').length) {
        $('.events-carousel').owlCarousel({
            loop: true,
            margin: 0,
            autoplay: true,
            autoplayTimeout: 5000,
            autoplayHoverPause: true,
            smartSpeed: 1000,
            dots: false,
            nav: true,
            navText: [
                '<i class="fa fa-angle-left"></i>',
                '<i class="fa fa-angle-right"></i>'
            ],
            touchDrag: true,
            mouseDrag: true,
            responsive: {
                0:   { items: 1 },
                576: { items: 1 },
                768: { items: 2 },
                992: { items: 2 }
            }
        });
    }

    /*--- Parallax ---*/
    if ($('[data-parallax="scroll"]').length) {
        $('[data-parallax="scroll"]').parallax();
    }

    /*--- About Section Parallax (scroll-driven) ---*/
    $(window).on('scroll', function () {
        var el = $('#aboutParallax');
        if (el.length === 0) return;
        var wrapper    = el.closest('.about-img-wrapper');
        var wrapperTop = wrapper.offset().top;
        var wrapperH   = wrapper.outerHeight();
        var scrollTop  = $(window).scrollTop();
        var windowH    = $(window).height();
        if (scrollTop + windowH < wrapperTop || scrollTop > wrapperTop + wrapperH) return;
        var progress = (scrollTop + windowH - wrapperTop) / (windowH + wrapperH);
        var offset   = (progress - 0.5) * 30;
        el.css('transform', 'translateY(' + offset + '%)');
    });
    $(window).trigger('scroll');

})(jQuery);



// ============================================================
// COUNTER ANIMATION
// ============================================================
function animateCounters() {
    document.querySelectorAll('.counter').forEach(function (counter) {
        var target = parseInt(counter.getAttribute('data-target'));
        var current = 0;
        var increment = target / 100;
        var timer = setInterval(function () {
            current += increment;
            if (current >= target) {
                counter.innerText = target;
                clearInterval(timer);
            } else {
                counter.innerText = Math.floor(current);
            }
        }, 20);
    });
}

var counterObserver = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
        if (entry.isIntersecting) {
            animateCounters();
            counterObserver.disconnect();
        }
    });
});

document.addEventListener('DOMContentLoaded', function () {
    var statsSection = document.querySelector('.py-5.bg-success');
    if (statsSection) counterObserver.observe(statsSection);

    if (typeof AOS !== 'undefined') {
        AOS.init({ duration: 1000, once: true, offset: 100 });
    }

    document.querySelectorAll('.alert').forEach(function (alert) {
        setTimeout(function () {
            alert.classList.add('fade');
            setTimeout(function () { alert.remove(); }, 500);
        }, 5000);
    });
});


// ============================================================
// LIGHTBOX
// ============================================================
function showLightbox(imageSrc) {
    var lightbox = document.createElement('div');
    lightbox.style.cssText = 'position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.9);z-index:9999;display:flex;align-items:center;justify-content:center;cursor:pointer;';
    lightbox.innerHTML = '<div style="max-width:90%;max-height:90%;position:relative;"><img src="' + imageSrc + '" style="max-width:100%;max-height:90vh;object-fit:contain;"><button style="position:absolute;top:-30px;right:0;background:none;border:none;color:white;font-size:2rem;cursor:pointer;line-height:1;">&times;</button></div>';
    document.body.appendChild(lightbox);
    lightbox.addEventListener('click', function (e) {
        if (e.target === lightbox || e.target.tagName === 'BUTTON') lightbox.remove();
    });
}


// ============================================================
// DONATION HELPERS
// ============================================================
function setAmount(amount) {
    var el = document.getElementById('amount');
    if (el) el.value = amount;
}

function setCurrency(currency) {
    var currencyInput = document.getElementById('currency');
    if (currencyInput) currencyInput.value = currency;
    var pkrAmounts = document.getElementById('pkr-amounts');
    var usdAmounts = document.getElementById('usd-amounts');
    var amountField = document.getElementById('amount');
    if (currency === 'PKR') {
        if (pkrAmounts) pkrAmounts.style.display = 'block';
        if (usdAmounts) usdAmounts.style.display = 'none';
        if (amountField) amountField.min = 100;
    } else {
        if (pkrAmounts) pkrAmounts.style.display = 'none';
        if (usdAmounts) usdAmounts.style.display = 'block';
        if (amountField) amountField.min = 5;
    }
}

function validateForm(formId) {
    var form = document.getElementById(formId);
    if (!form) return true;
    var inputs = form.querySelectorAll('input[required], textarea[required]');
    var isValid = true;
    inputs.forEach(function (input) {
        if (!input.value.trim()) { input.classList.add('is-invalid'); isValid = false; }
        else { input.classList.remove('is-invalid'); }
        if (input.type === 'email' && input.value) {
            if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(input.value)) {
                input.classList.add('is-invalid'); isValid = false;
            }
        }
    });
    return isValid;
}


// Team items — fade in on scroll using Animate.css + Waypoints
$('.team-item').each(function () {
    var $el = $(this);
    $el.waypoint(function () {
        $el.addClass('animated fadeInUp');
    }, {
        offset: '90%',
        triggerOnce: true
    });
});

// Parallax
$('[data-parallax="scroll"]').parallax();

(function ($) {
    "use strict";

    /*--- Loader ---*/
    setTimeout(function () {
        $('#loader').removeClass('show');
    }, 1);

    /*--- Sticky Navbar ---*/
    $(window).scroll(function () {
        if ($(this).scrollTop() > 200) {
            $('.navbar').addClass('nav-sticky');
        } else {
            $('.navbar').removeClass('nav-sticky');
        }
    });

    /*--- Back to Top ---*/
    $(window).scroll(function () {
        if ($(this).scrollTop() > 100) {
            $('.back-to-top').fadeIn('slow');
        } else {
            $('.back-to-top').fadeOut('slow');
        }
    });
    $('.back-to-top').click(function () {
        $('html, body').animate({scrollTop: 0}, 1500, 'easeInOutExpo');
        return false;
    });

    /*--- Hero Carousel ---*/
    $(".carousel .owl-carousel").owlCarousel({
        animateOut: 'slideOutDown',
        items: 1,
        autoplay: true,
        smartSpeed: 450,
        dots: false,
        loop: true,
        nav: true,
        navText: [
            '<i class="fa fa-angle-left" aria-hidden="true"></i>',
            '<i class="fa fa-angle-right" aria-hidden="true"></i>'
        ]
    });

    /*--- Hero Carousel Text Animation ---*/
    $(".carousel .owl-carousel").on('changed.owl.carousel', function (event) {
        var ct = $(this).find(".owl-item");
        ct.each(function () {
            $(this).find(".carousel-text h1").removeClass("animated slideInDown");
            $(this).find(".carousel-text p").removeClass("animated slideInDown");
            $(this).find(".carousel-text .btn").removeClass("animated slideInDown");
        });
        var idx = event.item.index;
        $(ct[idx]).find(".carousel-text h1").addClass("animated slideInDown");
        $(ct[idx]).find(".carousel-text p").addClass("animated slideInDown");
        $(ct[idx]).find(".carousel-text .btn").addClass("animated slideInDown");
    });

    /*--- Video Modal ---*/
    var $videoSrc;
    $('.btn-play').click(function () {
        $videoSrc = $(this).data("src");
    });
    $('#videoModal').on('shown.bs.modal', function () {
        $("#video").attr('src', $videoSrc + "?autoplay=1&modestbranding=1&showinfo=0");
    });
    $('#videoModal').on('hide.bs.modal', function () {
        $("#video").attr('src', $videoSrc);
    });

   // Testimonials Carousel — exact reference
$('.testimonials-carousel').owlCarousel({
    loop: true,
    margin: 30,
    autoplay: true,
    autoplayTimeout: 5000,
    autoplayHoverPause: true,
    smartSpeed: 1000,
    dots: true,
    nav: false,
    responsive: {
        0:   { items: 1 },
        576: { items: 1 },
        768: { items: 2 },
        992: { items: 3 }
    }
});

    /*--- Parallax ---*/
    $('[data-parallax="scroll"]').parallax();

})(jQuery);
// About section parallax — scroll-driven, stays inside wrapper
$(window).on('scroll', function () {
    var el = $('#aboutParallax');
    if (el.length === 0) return;

    var wrapper     = el.closest('.about-img-wrapper');
    var wrapperTop  = wrapper.offset().top;
    var wrapperH    = wrapper.outerHeight();
    var scrollTop   = $(window).scrollTop();
    var windowH     = $(window).height();

    // Only animate when wrapper is in viewport
    if (scrollTop + windowH < wrapperTop || scrollTop > wrapperTop + wrapperH) return;

    // Progress 0 (wrapper entering bottom) → 1 (wrapper leaving top)
    var progress = (scrollTop + windowH - wrapperTop) / (windowH + wrapperH);
    // Translate from -15% to +15% = 30% total travel
    var offset   = (progress - 0.5) * 30;

    el.css('transform', 'translateY(' + offset + '%)');
});

// Trigger once on load so image is positioned correctly on page load
$(window).trigger('scroll');

// Contact Form Validation
$('#contactForm').on('submit', function (e) {
    var valid = true;

    $(this).find('[required]').each(function () {
        var $input = $(this);
        var $error = $input.next('.help-block');

        if (!$input.val().trim()) {
            var msg = $input.data('validation-required-message') || 'This field is required.';
            $error.text(msg);
            $input.css('border-color', '#dc3545');
            valid = false;
        } else {
            $error.text('');
            $input.css('border-color', 'rgba(0,0,0,.1)');
        }
    });

    // Email format check
    var email = $('#email').val().trim();
    var emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (email && !emailRegex.test(email)) {
        $('#email').next('.help-block').text('Please enter a valid email address.');
        $('#email').css('border-color', '#dc3545');
        valid = false;
    }

    if (!valid) {
        e.preventDefault();
    }
});

// Clear error on input
$('#contactForm input, #contactForm textarea').on('input', function () {
    $(this).next('.help-block').text('');
    $(this).css('border-color', 'rgba(0,0,0,.1)');
});
// Back to Top
$(window).scroll(function () {
    if ($(this).scrollTop() > 100) {
        $('.back-to-top').fadeIn('slow');
    } else {
        $('.back-to-top').fadeOut('slow');
    }
});

$('.back-to-top').click(function () {
    $('html, body').animate({ scrollTop: 0 }, 1500, 'easeInOutExpo');
    return false;
});

// Loader
setTimeout(function () {
    $('#loader').removeClass('show');
}, 1);

// Events Carousel — for remaining events beyond first 2
if ($('.events-carousel').length) {
    $('.events-carousel').owlCarousel({
        loop: true,
        margin: 0,
        autoplay: true,
        autoplayTimeout: 5000,
        autoplayHoverPause: true,
        smartSpeed: 1000,
        dots: false,
        nav: true,
        navText: [
            '<i class="fa fa-angle-left"></i>',
            '<i class="fa fa-angle-right"></i>'
        ],
        touchDrag: true,
        mouseDrag: true,
        responsive: {
            0:   { items: 1 },
            576: { items: 1 },
            768: { items: 2 },
            992: { items: 2 }
        }
    });
}