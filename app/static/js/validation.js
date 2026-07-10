// Validation functions
function validatePhone(phone) {
    const phoneRegex = /^[0-9]{11}$/;
    return phoneRegex.test(phone);
}

function validateCNIC(cnic) {
    const cnicRegex = /^[0-9]{13}$/;
    return cnicRegex.test(cnic);
}

function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function validateName(name) {
    const nameRegex = /^[A-Za-z\s]{2,50}$/;
    return nameRegex.test(name);
}

function validateAmount(amount) {
    return amount && !isNaN(amount) && parseFloat(amount) >= 100;
}

// Show error message
function showError(input, message) {
    input.classList.add('is-invalid');
    let errorDiv = input.nextElementSibling;
    if (!errorDiv || !errorDiv.classList.contains('invalid-feedback')) {
        errorDiv = document.createElement('div');
        errorDiv.className = 'invalid-feedback';
        input.parentNode.insertBefore(errorDiv, input.nextSibling);
    }
    errorDiv.textContent = message;
}

// Remove error
function removeError(input) {
    input.classList.remove('is-invalid');
    let errorDiv = input.nextElementSibling;
    if (errorDiv && errorDiv.classList.contains('invalid-feedback')) {
        errorDiv.remove();
    }
}

// Real-time validation
document.addEventListener('DOMContentLoaded', function() {
    // Phone validation
    const phoneInputs = document.querySelectorAll('input[type="tel"], input[name="phone"], input[name="guardian_contact"], input[name="referrer_contact"]');
    phoneInputs.forEach(input => {
        input.addEventListener('input', function() {
            let value = this.value.replace(/\D/g, '');
            if (value.length > 11) value = value.slice(0, 11);
            this.value = value;
            if (value.length === 11) {
                removeError(this);
            }
        });
    });

    // CNIC validation
    const cnicInputs = document.querySelectorAll('input[name$="cnic"], input[name="father_cnic"], input[name="mother_cnic"], input[name="guardian_cnic"], input[name="reference_cnic"]');
    cnicInputs.forEach(input => {
        input.addEventListener('input', function() {
            let value = this.value.replace(/\D/g, '');
            if (value.length > 13) value = value.slice(0, 13);
            this.value = value;
            if (value.length === 13) {
                removeError(this);
            }
        });
    });

    // Name validation (no numbers or special chars)
    const nameInputs = document.querySelectorAll('input[name="full_name"], input[name="first_name"], input[name="last_name"], input[name="guardian_name"], input[name="reference_person"]');
    nameInputs.forEach(input => {
        input.addEventListener('input', function() {
            let value = this.value.replace(/[^A-Za-z\s]/g, '');
            this.value = value;
            if (value.length >= 2) {
                removeError(this);
            }
        });
    });
});