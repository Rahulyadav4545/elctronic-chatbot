// Modern Theme System with Sidebar
document.addEventListener('DOMContentLoaded', function() {
    const bodyRoot = document.getElementById('body-root');
    const lightBg = document.getElementById('light-bg');
    const darkBg = document.getElementById('dark-bg');
    const lightThemeBtn = document.getElementById('light-theme-btn');
    const darkThemeBtn = document.getElementById('dark-theme-btn');

    // Get saved theme or default to light
    let currentTheme = localStorage.getItem('theme') || 'light';
    
    // Apply theme function
    function applyTheme(theme) {
        if (theme === 'dark') {
            bodyRoot.setAttribute('data-theme', 'dark');
            lightBg.style.opacity = '0';
            darkBg.style.opacity = '1';
            
            // Update button states
            if (lightThemeBtn && darkThemeBtn) {
                lightThemeBtn.classList.remove('active', 'border-purple-600');
                lightThemeBtn.classList.add('border-gray-300');
                darkThemeBtn.classList.remove('border-gray-300');
                darkThemeBtn.classList.add('active', 'border-purple-600');
            }
        } else {
            bodyRoot.setAttribute('data-theme', 'light');
            lightBg.style.opacity = '1';
            darkBg.style.opacity = '0';
            
            // Update button states
            if (lightThemeBtn && darkThemeBtn) {
                darkThemeBtn.classList.remove('active', 'border-purple-600');
                darkThemeBtn.classList.add('border-gray-300');
                lightThemeBtn.classList.remove('border-gray-300');
                lightThemeBtn.classList.add('active', 'border-purple-600');
            }
        }
        console.log(`✅ Theme applied: ${theme}`);
    }

    // Initialize theme
    applyTheme(currentTheme);

    // Light theme button
    if (lightThemeBtn) {
        lightThemeBtn.addEventListener('click', () => {
            currentTheme = 'light';
            applyTheme(currentTheme);
            localStorage.setItem('theme', currentTheme);
        });
    }
    
    // Dark theme button
    if (darkThemeBtn) {
        darkThemeBtn.addEventListener('click', () => {
            currentTheme = 'dark';
            applyTheme(currentTheme);
            localStorage.setItem('theme', currentTheme);
        });
    }
    
    // Color customization
    const colorBtns = document.querySelectorAll('.color-btn');
    colorBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const color = btn.getAttribute('data-color');
            console.log(`🎨 Color selected: ${color}`);
            // Add visual feedback
            btn.style.transform = 'scale(1.2)';
            setTimeout(() => {
                btn.style.transform = 'scale(1)';
            }, 200);
        });
    });

    // Font Size Controls
    const fontIncrease = document.getElementById('font-increase');
    const fontDecrease = document.getElementById('font-decrease');
    const fontSizeDisplay = document.getElementById('font-size-display');
    
    let currentFontSize = parseInt(localStorage.getItem('fontSize')) || 16;
    document.body.style.fontSize = currentFontSize + 'px';
    fontSizeDisplay.textContent = currentFontSize + 'px';

    if (fontIncrease) {
        fontIncrease.addEventListener('click', () => {
            if (currentFontSize < 24) {
                currentFontSize += 2;
                document.body.style.fontSize = currentFontSize + 'px';
                fontSizeDisplay.textContent = currentFontSize + 'px';
                localStorage.setItem('fontSize', currentFontSize);
                console.log('Font size increased to:', currentFontSize);
            }
        });
    }

    if (fontDecrease) {
        fontDecrease.addEventListener('click', () => {
            if (currentFontSize > 12) {
                currentFontSize -= 2;
                document.body.style.fontSize = currentFontSize + 'px';
                fontSizeDisplay.textContent = currentFontSize + 'px';
                localStorage.setItem('fontSize', currentFontSize);
                console.log('Font size decreased to:', currentFontSize);
            }
        });
    }
});

document.addEventListener('DOMContentLoaded', function() {
    const chatContainer = document.getElementById('chat-container');
    const userInput = document.getElementById('user-input');
    const sendButton = document.getElementById('send-text');
    const imageUpload = document.getElementById('image-upload');
    const resultsContainer = document.getElementById('results');
    const statusText = document.getElementById('status-text');

    // Add message to chat with better styling
    function addMessage(content, isUser = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = isUser ? 'user-message mb-4' : 'bot-message mb-4';
        
        const contentDiv = document.createElement('div');
        if (isUser) {
            contentDiv.className = 'inline-block p-4 rounded-2xl max-w-md shadow-md';
            contentDiv.style.background = 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)';
            contentDiv.style.color = 'white';
        } else {
            contentDiv.className = 'inline-block bg-gradient-to-r from-blue-100 to-purple-100 dark:from-blue-900 dark:to-purple-900 p-4 rounded-2xl max-w-md shadow-md border border-gray-200 dark:border-white/10';
            contentDiv.innerHTML = `
                <div class="flex items-start gap-3">
                    <i class="fas fa-robot text-xl text-blue-600 dark:text-cyan-400"></i>
                    <p class="text-gray-800 dark:text-gray-200">${content}</p>
                </div>
            `;
            messageDiv.appendChild(contentDiv);
            chatContainer.appendChild(messageDiv);
            chatContainer.scrollTop = chatContainer.scrollHeight;
            return;
        }
        
        contentDiv.textContent = content;
        messageDiv.appendChild(contentDiv);
        chatContainer.appendChild(messageDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    // Show loading indicator
    function showLoading() {
        const loadingDiv = document.createElement('div');
        loadingDiv.id = 'loading';
        loadingDiv.className = 'bot-message mb-4';
        loadingDiv.innerHTML = `
            <div class="inline-block bg-gradient-to-r from-blue-100 to-purple-100 dark:from-blue-900 dark:to-purple-900 p-4 rounded-2xl shadow-md">
                <div class="flex items-center gap-3">
                    <div class="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600"></div>
                    <span class="text-gray-800 dark:text-gray-200">Analyzing<span class="loading-dots"></span></span>
                </div>
            </div>
        `;
        chatContainer.appendChild(loadingDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
        return loadingDiv;
    }

    // Remove loading indicator
    function removeLoading(loadingDiv) {
        if (loadingDiv && loadingDiv.parentNode) {
            chatContainer.removeChild(loadingDiv);
        }
    }

    // Display search results as chat messages
    function displayResults(matches, method = 'unknown') {
        console.log('Displaying results:', matches);
        
        if (!matches || matches.length === 0) {
            addMessage("I couldn't find any matching items. Could you try a different description?");
            return;
        }
        
        // Create results message
        const resultsDiv = document.createElement('div');
        resultsDiv.className = 'bot-message mb-4 animate-fadeIn';
        
        let resultsHTML = `
            <div class="flex items-start space-x-3">
                <div class="w-10 h-10 rounded-full bg-gray-300 flex items-center justify-center flex-shrink-0">
                    <i class="fas fa-robot text-gray-600"></i>
                </div>
                <div class="flex-1">
                    <div class="bg-gray-200 dark:bg-gray-700 rounded-2xl rounded-tl-none p-4 max-w-full">
                        <p class="text-gray-800 dark:text-gray-200 text-sm mb-3 font-semibold">
                            📦 Found ${matches.length} matching items:
                        </p>
                        <div class="space-y-3">
        `;
        
        // Add each result as a card with shopping links
        matches.forEach((item, index) => {
            const price = item.price || 'Contact for price';
            const shop = item.shop || 'Online Store';
            const description = item.ai_description || item.description || 'No description available';
            const imageUrl = item.image_url || item.image_path || item.image || 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=300&h=200&fit=crop';
            const productLink = item.link || item.displayLink || '#';
            const scorePercent = Math.round((item.score || 0.9) * 100);
            const bestMatch = index === 0 ? '<span class="text-xs bg-yellow-400 text-gray-900 px-2 py-0.5 rounded-full ml-2">🏆 Best</span>' : '';
            
            resultsHTML += `
                <div class="bg-white dark:bg-gray-800 rounded-xl overflow-hidden border border-gray-200 dark:border-gray-600 hover:shadow-xl transition-all">
                    <!-- Product Image - Clickable -->
                    <a href="${productLink}" target="_blank" rel="noopener noreferrer" class="block">
                        <div class="relative h-32 bg-gradient-to-br from-purple-100 to-blue-100 dark:from-gray-700 dark:to-gray-600 flex items-center justify-center overflow-hidden group">
                            <img src="${imageUrl}" alt="${item.name}" 
                                 class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300" 
                                 onerror="this.src='https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=300&h=200&fit=crop';">
                            <div class="absolute inset-0 bg-black opacity-0 group-hover:opacity-20 transition-opacity"></div>
                            <div class="absolute top-2 right-2 bg-green-500 text-white text-xs font-bold px-2 py-1 rounded-full">
                                ${scorePercent}% Match
                            </div>
                            <div class="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
                                <span class="bg-white text-purple-600 px-3 py-1 rounded-full text-xs font-bold">
                                    <i class="fas fa-external-link-alt mr-1"></i>View Product
                                </span>
                            </div>
                        </div>
                    </a>
                    
                    <!-- Product Details -->
                    <div class="p-3">
                        <!-- Product Name - Clickable -->
                        <a href="${productLink}" target="_blank" rel="noopener noreferrer" class="block hover:text-purple-600 transition-colors">
                            <h4 class="font-bold text-gray-800 dark:text-white text-sm mb-1 flex items-center">
                                ${item.name}
                                ${bestMatch}
                            </h4>
                        </a>
                        <p class="text-xs text-gray-600 dark:text-gray-400 mb-2 line-clamp-2">${description}</p>
                        
                        <!-- Shop and Price - Clickable -->
                        <div class="flex items-center justify-between mb-3">
                            <span class="text-xs bg-purple-100 dark:bg-purple-900 text-purple-700 dark:text-purple-300 px-2 py-1 rounded flex items-center">
                                <i class="fas fa-store mr-1"></i>${shop}
                            </span>
                            <a href="${productLink}" target="_blank" rel="noopener noreferrer" 
                               class="text-sm font-bold text-green-600 dark:text-green-400 hover:text-green-700 hover:underline transition-colors">
                                ${price} <i class="fas fa-arrow-right text-xs ml-1"></i>
                            </a>
                        </div>
                        
                        <!-- Buy Now Button -->
                        <a href="${productLink}" target="_blank" rel="noopener noreferrer" 
                           class="block w-full bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 text-white text-center py-2 rounded-lg text-sm font-bold mb-2 transition-all transform hover:scale-105">
                            <i class="fas fa-shopping-cart mr-2"></i>Buy Now
                        </a>
                        
                        <!-- Feedback Buttons -->
                        <div class="flex gap-2 pt-2 border-t border-gray-200 dark:border-gray-600">
                            <button onclick="submitFeedback('${item.id}', '${item.name}', 'positive')" 
                                    class="flex-1 bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 text-white px-3 py-1.5 rounded-lg text-xs font-medium transition-all transform hover:scale-105">
                                <i class="fas fa-thumbs-up mr-1"></i> Helpful
                            </button>
                            <button onclick="submitFeedback('${item.id}', '${item.name}', 'negative')" 
                                    class="flex-1 bg-gradient-to-r from-red-500 to-red-600 hover:from-red-600 hover:to-red-700 text-white px-3 py-1.5 rounded-lg text-xs font-medium transition-all transform hover:scale-105">
                                <i class="fas fa-thumbs-down mr-1"></i> Not Helpful
                            </button>
                        </div>
                    </div>
                </div>
            `;
        });
        
        resultsHTML += `
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        resultsDiv.innerHTML = resultsHTML;
        chatContainer.appendChild(resultsDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    // Handle text search
    async function handleTextSearch() {
        const query = userInput.value.trim();
        if (!query) return;
        
        // Store current query for feedback
        currentQuery = query;
        
        // Add user message to chat
        addMessage(query, true);
        userInput.value = '';
        
        const loading = showLoading();
        
        try {
            const response = await fetch('/api/identify_text', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ query })
            });
            
            const data = await response.json();
            removeLoading(loading);
            
            if (data.error) {
                addMessage(`Error: ${data.error}`);
                return;
            }
            
            // Handle chat responses (non-electronic queries)
            if (data.method === 'chat_response') {
                addMessage(data.message);
                return;
            }
            
            if (data.matches && data.matches.length > 0) {
                displayResults(data.matches, data.method);
                let methodText = '🔍 Semantic search';
                if (data.method === 'google_shopping') {
                    methodText = '🛒 Google Shopping (Live Results)';
                } else if (data.method === 'mock_data') {
                    methodText = '📦 Electronics Database';
                } else if (data.method === 'ai_powered') {
                    methodText = '🤖 AI-powered search';
                }
                addMessage(`Found ${data.matches.length} matching items using ${methodText}!`);
            } else {
                addMessage("I couldn't find any matching items. Could you try a different description?");
            }
        } catch (error) {
            removeLoading(loading);
            addMessage("Sorry, something went wrong. Please try again.");
            console.error('Error:', error);
        }
    }

    // Handle image search
    async function handleImageSearch(file) {
        const formData = new FormData();
        formData.append('image', file);
        
        const loading = showLoading();
        
        try {
            const response = await fetch('/api/identify_image', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            removeLoading(loading);
            
            if (data.error) {
                addMessage(`Error: ${data.error}`);
                return;
            }
            
            if (data.matches && data.matches.length > 0) {
                displayResults(data.matches, data.method);
                addMessage(`Found ${data.matches.length} matching items from your image!`);
            } else {
                addMessage("I'm not confident about this image. Could you try a different one or add a description?");
            }
        } catch (error) {
            removeLoading(loading);
            addMessage("Sorry, something went wrong while processing the image.");
            console.error('Error:', error);
        }
    }

    // Event listeners
    sendButton.addEventListener('click', handleTextSearch);
    
    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleTextSearch();
        }
    });
    
    imageUpload.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            addMessage(`[Uploaded: ${file.name}]`, true);
            handleImageSearch(file);
        }
    });
});

// Global function for feedback (called from card buttons)
let currentQuery = '';

function submitFeedback(itemId, itemName, feedbackType) {
    fetch('/api/feedback', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            query: currentQuery,
            result_id: itemId,
            result_name: itemName,
            feedback: feedbackType
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            // Show a nice toast notification
            const toast = document.createElement('div');
            toast.className = 'fixed bottom-4 right-4 bg-green-500 text-white px-6 py-3 rounded-lg shadow-lg z-50 animate-bounce';
            toast.innerHTML = '<i class="fas fa-check-circle mr-2"></i>Thank you for your feedback!';
            document.body.appendChild(toast);
            setTimeout(() => toast.remove(), 3000);
        }
    })
    .catch(error => {
        console.error('Error submitting feedback:', error);
    });
}