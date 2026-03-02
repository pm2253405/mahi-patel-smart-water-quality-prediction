document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('prediction-form');
    const resultContainer = document.getElementById('result-container');
    const resultTitle = document.getElementById('result-title');
    const resultDesc = document.getElementById('result-desc');
    const confidenceVal = document.getElementById('confidence-val');
    const confidenceCircle = document.getElementById('confidence-circle');
    const submitBtn = document.getElementById('submit-btn');

    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            // UI state
            const originalBtnText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<span>Analyzing...</span>';
            submitBtn.disabled = true;
            resultContainer.classList.add('hidden');

            // Gather data
            const formData = new FormData(form);
            const data = {};
            formData.forEach((value, key) => data[key] = parseFloat(value));

            try {
                const response = await fetch('/predict', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (result.success) {
                    // Remove existing color classes
                    resultTitle.classList.remove('text-success', 'text-danger');
                    confidenceCircle.classList.remove('stroke-success', 'stroke-danger');

                    if (result.potable) {
                        resultTitle.textContent = 'Potable (Safe)';
                        resultTitle.classList.add('text-success');
                        confidenceCircle.classList.add('stroke-success');
                        resultDesc.textContent = 'This water is predicted to be safe for human consumption.';
                    } else {
                        resultTitle.textContent = 'Not Potable (Unsafe)';
                        resultTitle.classList.add('text-danger');
                        confidenceCircle.classList.add('stroke-danger');
                        resultDesc.textContent = 'This water is predicted to be unsafe for human consumption.';
                    }

                    // Animate confidence circle
                    const conf = result.confidence;

                    // Delay to allow CSS transition to reset and container to appear
                    setTimeout(() => {
                        resultContainer.classList.remove('hidden');
                        animateValue(confidenceVal, 0, conf, 1500);
                        confidenceCircle.setAttribute('stroke-dasharray', `${conf}, 100`);

                        // Scroll smoothly to the result component slightly after it is visible
                        setTimeout(() => {
                            resultContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });
                        }, 100);
                    }, 50);

                } else {
                    alert('Error: ' + result.error);
                }

            } catch (error) {
                console.error(error);
                alert('An error occurred during prediction.');
            } finally {
                submitBtn.innerHTML = originalBtnText;
                submitBtn.disabled = false;
            }
        });
    }

    // Number animation function
    function animateValue(obj, start, end, duration) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            obj.innerHTML = (progress * (end - start) + start).toFixed(1);
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };
        window.requestAnimationFrame(step);
    }
});
