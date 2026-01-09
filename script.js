document.addEventListener('DOMContentLoaded', () => {
    const navLinks = document.querySelectorAll('.nav-link');
    const views = document.querySelectorAll('.view-section');
    const searchBtn = document.getElementById('search-trigger');
    const ragResult = document.getElementById('rag-result');
    const featuresGrid = document.getElementById('features-grid');
    const confidenceFill = document.querySelector('.confidence-fill');
    const aiAnswerText = document.getElementById('ai-answer-text');
    const sourcesList = document.getElementById('sources-list');
    const daysSlider = document.getElementById('days-slider');
    const daysDisplay = document.getElementById('days-display');

    // Navigation Logic
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();

            // Update Nav State
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');

            // Switch View
            const target = link.dataset.target;
            views.forEach(view => view.classList.remove('active'));

            if (target === 'home') {
                document.getElementById('home-view').classList.add('active');
            } else if (target === 'itinerary') {
                document.getElementById('itinerary-view').classList.add('active');
            } else if (target === 'safety') {
                document.getElementById('safety-view').classList.add('active');
            }
        });
    });

    // Slider Logic
    if (daysSlider) {
        daysSlider.addEventListener('input', (e) => {
            daysDisplay.textContent = e.target.value;
        });
    }

    const searchPlace = document.getElementById('search-place');
    const searchDesc = document.getElementById('search-desc');

    // Search / RAG Logic
    window.fillSearch = (text) => {
        // Simple heuristic to split text for demo
        const parts = text.split(' for ');
        if (parts.length > 1) {
            searchPlace.value = parts[1]; // e.g. "Tokyo"
            searchDesc.value = parts[0];  // e.g. "Transport guide"
        } else {
            searchDesc.value = text;
        }
        // optionally auto submit
        handleSearch();
    };

    searchBtn.addEventListener('click', handleSearch);
    [searchPlace, searchDesc].forEach(input => {
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') handleSearch();
        });
    });

    async function handleSearch() {
        // Combine inputs for logic
        const place = searchPlace.value.trim();
        const desc = searchDesc.value.trim();

        if (!place || !desc) {
            alert("Please fill in both destination and your question.");
            return;
        }

        // UI Loading State
        searchBtn.innerHTML = '<i class="fa-solid fa-circle-notch fa-spin"></i>';
        featuresGrid.style.display = 'none';
        ragResult.style.display = 'none';

        try {
            const response = await fetch('http://localhost:8000/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    destination: place,
                    question: desc
                })
            });

            if (!response.ok) throw new Error("API Request Failed");

            const data = await response.json();

            // Render content
            aiAnswerText.innerHTML = data.answer.replace(/\n\n/g, '<br><br>').replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

            // Render sources
            if (data.sources && data.sources.length > 0) {
                sourcesList.innerHTML = data.sources.map(src => `
                    <div class="source-item">
                        <i class="fa-solid fa-file-lines" style="color: var(--primary);"></i>
                        <span style="flex: 1; font-size: 14px;">${src.name}</span>
                        <span class="source-score">${(src.score * 100).toFixed(0)}% Match</span>
                    </div>
                `).join('');
            } else {
                sourcesList.innerHTML = '<div style="padding:10px; color: #888;">No specific sources found. Using general knowledge.</div>';
            }


            // Show Result
            ragResult.style.display = 'block';

            // Animation for appearance
            requestAnimationFrame(() => {
                ragResult.style.opacity = '1';
                ragResult.style.transform = 'translateY(0)';

                // Animate Confidence Bar
                confidenceFill.style.width = '0%';
                setTimeout(() => {
                    confidenceFill.style.width = `${data.confidence}%`;
                }, 300);
            });

        } catch (err) {
            console.error(err);
            aiAnswerText.innerHTML = `<div style="color: var(--danger)">Error connecting to AI server. Please ensure backend is running at localhost:8000.</div>`;
            ragResult.style.display = 'block';
            ragResult.style.opacity = '1';
        } finally {
            // Reset Button
            searchBtn.innerHTML = '<i class="fa-solid fa-sparkles"></i> Ask AI';
        }
    }
});
