// Custom JavaScript for Flask Cognito App

$(document).ready(function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    });
    
    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'))
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl)
    });
    
    // Auto-hide alerts after 5 seconds
    $('.alert').each(function() {
        var alert = $(this);
        setTimeout(function() {
            alert.fadeOut('slow');
        }, 5000);
    });
    
    // Add loading animation to forms
    $('form').on('submit', function() {
        var submitBtn = $(this).find('button[type="submit"], input[type="submit"]');
        if (submitBtn.length) {
            submitBtn.prop('disabled', true);
            submitBtn.html('<span class="spinner-border spinner-border-sm me-2" role="status"></span>Loading...');
        }
    });
    
    // Add smooth scrolling to anchor links
    $('a[href*="#"]:not([href="#"])').click(function() {
        if (location.pathname.replace(/^\//, '') == this.pathname.replace(/^\//, '') && location.hostname == this.hostname) {
            var target = $(this.hash);
            target = target.length ? target : $('[name=' + this.hash.slice(1) + ']');
            if (target.length) {
                $('html, body').animate({
                    scrollTop: target.offset().top - 70
                }, 1000);
                return false;
            }
        }
    });
    
    // Add animation to cards on page load
    $('.card').each(function(index) {
        var card = $(this);
        setTimeout(function() {
            card.addClass('fade-in');
        }, index * 100);
    });
});

// Global AJAX setup
$.ajaxSetup({
    beforeSend: function(xhr, settings) {
        if (!/^(GET|HEAD|OPTIONS|TRACE)$/i.test(settings.type) && !this.crossDomain) {
            xhr.setRequestHeader("X-CSRFToken", $('meta[name=csrf-token]').attr('content'));
        }
    }
});

// Utility functions
window.AppUtils = {
    // Show loading overlay
    showLoading: function() {
        if ($('.loading-overlay').length === 0) {
            $('body').append(`
                <div class="loading-overlay">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                </div>
            `);
        }
    },
    
    // Hide loading overlay
    hideLoading: function() {
        $('.loading-overlay').remove();
    },
    
    // Show toast notification
    showToast: function(message, type = 'info') {
        var toastHtml = `
            <div class="toast align-items-center text-white bg-${type} border-0" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="d-flex">
                    <div class="toast-body">
                        ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;
        
        // Create toast container if it doesn't exist
        if ($('.toast-container').length === 0) {
            $('body').append('<div class="toast-container position-fixed top-0 end-0 p-3"></div>');
        }
        
        var $toast = $(toastHtml);
        $('.toast-container').append($toast);
        
        var toast = new bootstrap.Toast($toast[0]);
        toast.show();
        
        // Remove toast element after it's hidden
        $toast.on('hidden.bs.toast', function() {
            $(this).remove();
        });
    },
    
    // Confirm dialog
    confirm: function(message, callback) {
        if (confirm(message)) {
            callback();
        }
    },
    
    // Format date
    formatDate: function(dateString) {
        if (!dateString) return 'N/A';
        var date = new Date(dateString);
        return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
    },
    
    // Debounce function
    debounce: function(func, wait, immediate) {
        var timeout;
        return function() {
            var context = this, args = arguments;
            var later = function() {
                timeout = null;
                if (!immediate) func.apply(context, args);
            };
            var callNow = immediate && !timeout;
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
            if (callNow) func.apply(context, args);
        };
    },
    
    // AJAX helper
    ajax: function(options) {
        var defaults = {
            type: 'GET',
            dataType: 'json',
            beforeSend: function() {
                AppUtils.showLoading();
            },
            complete: function() {
                AppUtils.hideLoading();
            },
            error: function(xhr, status, error) {
                console.error('AJAX Error:', error);
                AppUtils.showToast('An error occurred: ' + error, 'danger');
            }
        };
        
        return $.ajax($.extend({}, defaults, options));
    }
};

// Custom form validation
window.FormValidator = {
    // Validate email
    email: function(email) {
        var re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    },
    
    // Validate password strength
    password: function(password) {
        return {
            length: password.length >= 8,
            uppercase: /[A-Z]/.test(password),
            lowercase: /[a-z]/.test(password),
            number: /\d/.test(password),
            special: /[!@#$%^&*(),.?":{}|<>]/.test(password)
        };
    },
    
    // Show validation message
    showMessage: function(field, message, type = 'danger') {
        var $field = $(field);
        var $feedback = $field.siblings('.invalid-feedback, .valid-feedback');
        
        if ($feedback.length === 0) {
            $feedback = $('<div class="' + (type === 'success' ? 'valid-feedback' : 'invalid-feedback') + '"></div>');
            $field.after($feedback);
        }
        
        $feedback.removeClass('invalid-feedback valid-feedback')
                .addClass(type === 'success' ? 'valid-feedback' : 'invalid-feedback')
                .text(message);
        
        $field.removeClass('is-valid is-invalid')
              .addClass(type === 'success' ? 'is-valid' : 'is-invalid');
    },
    
    // Clear validation message
    clearMessage: function(field) {
        var $field = $(field);
        $field.removeClass('is-valid is-invalid');
        $field.siblings('.invalid-feedback, .valid-feedback').remove();
    }
};

// Page-specific initialization
window.PageInit = {
    dashboard: function() {
        console.log('Dashboard page initialized');
        // Add any dashboard-specific initialization here
    },
    
    login: function() {
        console.log('Login page initialized');
        // Add any login-specific initialization here
    },
    
    profile: function() {
        console.log('Profile page initialized');
        // Add any profile-specific initialization here
    }
};

// Initialize page-specific functionality based on body class
$(document).ready(function() {
    var bodyClass = $('body').attr('class') || '';
    
    if (bodyClass.includes('dashboard')) {
        PageInit.dashboard();
    } else if (bodyClass.includes('login')) {
        PageInit.login();
    } else if (bodyClass.includes('profile')) {
        PageInit.profile();
    }
});

// Export globals for use in templates
window.$ = $;
window.jQuery = $;
