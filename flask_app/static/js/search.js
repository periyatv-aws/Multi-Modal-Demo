// Client-side search functionality
document.addEventListener('DOMContentLoaded', function() {
    const searchBtn = document.getElementById('search-button');
    const queryInput = document.getElementById('search-input');
    
    // Add event listener for search button
    searchBtn.addEventListener('click', performSearch);
    
    // Add event listener for Enter key in input field
    queryInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            performSearch();
        }
    });
    
    async function performSearch() {
        const query = queryInput.value.trim();
        
        // Validate query
        if (query.length < 3) {
            alert('Please enter at least 3 characters');
            return;
        }
        
        // Show loading indicators
        showLoadingIndicators();
        
        try {
            // Call the search endpoint
            const response = await fetch('/search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ query: query })
            });
            
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.error || `Search failed with status ${response.status}`);
            }
            
            const data = await response.json();
            
            // Render results
            renderResults('nova-results', data.nova_results);
            renderResults('titan-results', data.titan_results);
            
            // Display comparison features
            displayComparisonFeatures(data.nova_results, data.titan_results);
        } catch (error) {
            console.error('Search error:', error);
            alert(`Search failed: ${error.message}. Please try again.`);
        } finally {
            // Hide loading indicators
            hideLoadingIndicators();
        }
    }
    
    function showLoadingIndicators() {
        // Show loading indicators
        document.getElementById('nova-loading').style.display = 'block';
        document.getElementById('titan-loading').style.display = 'block';
        
        // Clear previous results
        document.getElementById('nova-results').innerHTML = '';
        document.getElementById('titan-results').innerHTML = '';
        
        // Hide comparison summary
        document.getElementById('comparison-summary').style.display = 'none';
    }
    
    function hideLoadingIndicators() {
        // Hide loading indicators
        document.getElementById('nova-loading').style.display = 'none';
        document.getElementById('titan-loading').style.display = 'none';
    }
    
    function renderResults(containerId, results) {
        const container = document.getElementById(containerId);
        const loadingElement = container.parentElement.querySelector('.loading-indicator');
        
        // Hide loading indicator for this panel
        if (loadingElement) {
            loadingElement.style.display = 'none';
        }
        
        // Ensure we have results to display
        if (!results || results.length === 0) {
            container.innerHTML = '<p>No results found</p>';
            return;
        }
        
        // Display results (at least top 10 as per requirements)
        // The backend ensures we get at most 10 results, but we'll display whatever we have
        container.innerHTML = results.map(result => `
            <div class="result-item" data-s3-path="${result.s3_path}" data-image-name="${result.image_name}">
                <img src="${result.thumbnail_url}" alt="${result.image_name}">
                <p class="similarity-score">${(result.similarity_score * 100).toFixed(1)}%</p>
                <p class="image-name">${result.image_name}</p>
            </div>
        `).join('');
        
        // Add click event listeners to result items
        const resultItems = container.querySelectorAll('.result-item');
        resultItems.forEach(item => {
            item.addEventListener('click', function() {
                const s3Path = this.getAttribute('data-s3-path');
                const imageName = this.getAttribute('data-image-name');
                // Construct the full-size image URL using the image proxy route
                const fullImageUrl = `/image/${s3Path.replace('s3://', '')}`;
                showFullSizeImage(fullImageUrl, imageName);
            });
        });
    }
    
    function displayComparisonFeatures(novaResults, titanResults) {
        // Show the comparison summary section
        const comparisonSummary = document.getElementById('comparison-summary');
        comparisonSummary.style.display = 'block';
        
        // Display total result counts
        document.getElementById('nova-count').textContent = novaResults.length;
        document.getElementById('titan-count').textContent = titanResults.length;
        
        // Calculate and display average similarity scores
        const novaAvgScore = novaResults.length > 0 
            ? novaResults.reduce((sum, result) => sum + result.similarity_score, 0) / novaResults.length 
            : 0;
        const titanAvgScore = titanResults.length > 0 
            ? titanResults.reduce((sum, result) => sum + result.similarity_score, 0) / titanResults.length 
            : 0;
            
        document.getElementById('nova-avg-score').textContent = (novaAvgScore * 100).toFixed(1) + '%';
        document.getElementById('titan-avg-score').textContent = (titanAvgScore * 100).toFixed(1) + '%';
        
        // Highlight differences in result ordering
        highlightOrderingDifferences(novaResults, titanResults);
    }
    
    function highlightOrderingDifferences(novaResults, titanResults) {
        // Get the ordering differences element
        const orderingDifferences = document.getElementById('ordering-differences');
        
        // Create sets of image names for each model
        const novaImageNames = new Set(novaResults.map(result => result.image_name));
        const titanImageNames = new Set(titanResults.map(result => result.image_name));
        
        // Check if there are any differences in the result sets
        const hasDifferentResults = 
            novaImageNames.size !== titanImageNames.size ||
            ![...novaImageNames].every(name => titanImageNames.has(name));
        
        // Check if the order is different (only if they have the same results)
        let hasDifferentOrder = false;
        if (!hasDifferentResults && novaResults.length === titanResults.length) {
            for (let i = 0; i < novaResults.length; i++) {
                if (novaResults[i].image_name !== titanResults[i].image_name) {
                    hasDifferentOrder = true;
                    break;
                }
            }
        }
        
        // Show/hide the ordering differences message
        if (hasDifferentResults || hasDifferentOrder) {
            orderingDifferences.style.display = 'block';
        } else {
            orderingDifferences.style.display = 'none';
        }
        
        // Add visual highlighting to result items that differ
        highlightDifferentItems(novaResults, titanResults);
    }
    
    function highlightDifferentItems(novaResults, titanResults) {
        // Create maps of image names to their positions
        const novaPositions = new Map();
        const titanPositions = new Map();
        
        novaResults.forEach((result, index) => {
            novaPositions.set(result.image_name, index);
        });
        
        titanResults.forEach((result, index) => {
            titanPositions.set(result.image_name, index);
        });
        
        // Highlight items that are in different positions or only in one model
        highlightPanelItems('nova-results', novaResults, titanPositions);
        highlightPanelItems('titan-results', titanResults, novaPositions);
    }
    
    function highlightPanelItems(panelId, results, otherModelPositions) {
        const panel = document.getElementById(panelId);
        const items = panel.querySelectorAll('.result-item');
        
        items.forEach((item, index) => {
            const imageName = item.getAttribute('data-image-name');
            const otherPosition = otherModelPositions.get(imageName);
            
            // Remove any existing highlight classes
            item.classList.remove('unique-result', 'different-order');
            
            if (otherPosition === undefined) {
                // Unique to this model
                item.classList.add('unique-result');
            } else if (otherPosition !== index) {
                // Same result but in different position
                item.classList.add('different-order');
            }
        });
    }
    
    function showFullSizeImage(imageUrl, imageName) {
        // Create modal overlay
        const modal = document.createElement('div');
        modal.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0, 0, 0, 0.8);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 10000;
            backdrop-filter: blur(2px);
        `;
        modal.id = 'image-modal';
        
        // Create modal content
        const modalContent = document.createElement('div');
        modalContent.style.cssText = `
            position: relative;
            max-width: 90%;
            max-height: 90%;
            background: white;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.5);
        `;
        
        // Create close button
        const closeButton = document.createElement('button');
        closeButton.innerHTML = '&times;';
        closeButton.style.cssText = `
            position: absolute;
            top: 10px;
            right: 15px;
            background: none;
            border: none;
            font-size: 30px;
            cursor: pointer;
            color: #333;
            padding: 0;
            width: 30px;
            height: 30px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 50%;
            transition: background-color 0.2s;
        `;
        closeButton.addEventListener('mouseover', () => {
            closeButton.style.backgroundColor = 'rgba(0, 0, 0, 0.1)';
        });
        closeButton.addEventListener('mouseout', () => {
            closeButton.style.backgroundColor = 'transparent';
        });
        
        // Create image element
        const img = document.createElement('img');
        img.src = imageUrl;
        img.alt = imageName;
        img.style.cssText = `
            max-width: 100%;
            max-height: 80vh;
            display: block;
            margin: 0 auto;
            border-radius: 4px;
        `;
        
        // Create image name caption
        const caption = document.createElement('p');
        caption.textContent = imageName;
        caption.style.cssText = `
            text-align: center;
            margin: 15px 0 0 0;
            font-weight: 500;
            color: #333;
            word-break: break-all;
        `;
        
        // Close modal when clicking on the overlay (but not the content)
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                document.body.removeChild(modal);
            }
        });
        
        // Close modal with close button
        closeButton.addEventListener('click', function() {
            document.body.removeChild(modal);
        });
        
        // Close modal with Escape key
        const closeOnEscape = function(e) {
            if (e.key === 'Escape' && document.getElementById('image-modal')) {
                document.body.removeChild(modal);
                document.removeEventListener('keydown', closeOnEscape);
            }
        };
        document.addEventListener('keydown', closeOnEscape);
        
        // Assemble and show modal
        modalContent.appendChild(closeButton);
        modalContent.appendChild(img);
        modalContent.appendChild(caption);
        modal.appendChild(modalContent);
        document.body.appendChild(modal);
    }
});
