# Frontend Integration Guide for admin.js

## Important: Opportunity Management Backend Integration

The opportunity form submission in `static/admin.js` needs to be updated to call the Flask backend instead of creating cards locally.

### Current Implementation (Lines 341-421)
The current code creates opportunity cards directly in the DOM without persisting to the database.

### Required Changes:

#### 1. Add Load Opportunities Function (After Dashboard Display)
After the `showDashboard()` function, add:

```javascript
// Load opportunities from backend when dashboard displays
function loadOpportunities() {
    fetch('/api/opportunities', {
        method: 'GET',
        credentials: 'include'
    })
    .then(res => {
        if (res.status === 401) return { opportunities: [], count: 0 };
        return res.json();
    })
    .then(data => {
        const grid = document.querySelector('.opportunities-grid');
        if (!grid) return;
        grid.innerHTML = '';
        
        if (data.count === 0) {
            grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 40px; color: #999;">No opportunities created yet. Click "Add New Opportunity" to get started.</div>';
            return;
        }
        
        data.opportunities.forEach(opp => {
            createOpportunityCard(opp);
        });
    })
    .catch(err => console.error('Error loading opportunities:', err));
}
```

#### 2. Call Load Opportunities in showDashboard
Inside the `showDashboard()` function, after displaying the menu, add:

```javascript
// Load opportunities
loadOpportunitySection();
```

where loadOpportunitySection is defined as:

```javascript
function loadOpportunitySection() {
    const opportunitySection = document.getElementById('opportunitySection');
    if (opportunitySection && opportunitySection.classList.contains('active')) {
        loadOpportunities();
    }
}
```

#### 3. Update Opportunity Form Submission
Replace the entire opportunity form submission (lines 341-421) with:

```javascript
let editingOpportunityId = null;

function openOpportunityModal(opportunityId = null) {
    editingOpportunityId = opportunityId;
    const form = document.getElementById('opportunityForm');
    
    if (opportunityId) {
        // Edit mode
        const grid = document.querySelector('.opportunities-grid');
        const card = grid.querySelector(`[data-id="${opportunityId}"]`);
        if (card && card.oppData) {
            const oppData = card.oppData;
            document.getElementById('oppName').value = oppData.name;
            document.getElementById('oppDuration').value = oppData.duration;
            document.getElementById('oppStartDate').value = oppData.start_date;
            document.getElementById('oppDescription').value = oppData.description;
            document.getElementById('oppSkills').value = oppData.skills.join(', ');
            document.getElementById('oppCategory').value = oppData.category;
            document.getElementById('oppFuture').value = oppData.future_opportunities;
            document.getElementById('oppMaxApplicants').value = oppData.max_applicants || '';
        }
    } else {
        form.reset();
    }
    
    document.getElementById('opportunityModal').classList.add('active');
}

document.getElementById('opportunityForm').addEventListener('submit', function(e) {
    e.preventDefault();

    const name = document.getElementById('oppName').value.trim();
    const duration = document.getElementById('oppDuration').value.trim();
    const startDate = document.getElementById('oppStartDate').value;
    const description = document.getElementById('oppDescription').value.trim();
    const skillsRaw = document.getElementById('oppSkills').value.trim();
    const category = document.getElementById('oppCategory').value;
    const futureOpportunities = document.getElementById('oppFuture').value.trim();
    const maxApplicants = document.getElementById('oppMaxApplicants').value.trim();

    if (!name || !duration || !startDate || !description || !skillsRaw || !category || !futureOpportunities) {
        showToast('Please fill all required fields');
        return;
    }

    const payload = {
        name, duration, startDate, description,
        skills: skillsRaw,
        category,
        futureOpportunities,
        maxApplicants: maxApplicants ? parseInt(maxApplicants) : null
    };

    const url = editingOpportunityId ? `/api/opportunities/${editingOpportunityId}` : '/api/opportunities';
    const method = editingOpportunityId ? 'PUT' : 'POST';

    fetch(url, {
        method,
        headers: {'Content-Type': 'application/json'},
        credentials: 'include',
        body: JSON.stringify(payload)
    })
    .then(res => res.json())
    .then(data => {
        if (data.opportunity || data.message) {
            showToast(editingOpportunityId ? 'Opportunity updated!' : 'Opportunity created!');
            editingOpportunityId = null;
            closeOpportunityModal();
            loadOpportunities();
        } else if (data.errors) {
            showToast('Please fix errors in the form');
        } else {
            showToast(data.error || 'Failed to save opportunity');
        }
    })
    .catch(err => {
        console.error('Error:', err);
        showToast('Failed to save opportunity');
    });
});
```

#### 4. Create Opportunity Card Function
Add this function to handle card creation dynamically:

```javascript
function createOpportunityCard(oppData) {
    const card = document.createElement('div');
    card.className = 'opportunity-card';
    card.setAttribute('data-id', oppData.id);
    card.oppData = oppData;
    
    const skills = Array.isArray(oppData.skills) ? oppData.skills : oppData.skills.split(',').map(s => s.trim());
    const applicantsCount = oppData.max_applicants ? `${oppData.max_applicants} applicants` : '0 applicants';
    
    card.innerHTML = `
        <div class="opportunity-card-header">
            <h5>${escapeHtml(oppData.name)}</h5>
            <div class="opportunity-meta">
                <span><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>${escapeHtml(oppData.duration)}</span>
                <span><svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>${escapeHtml(oppData.start_date)}</span>
            </div>
        </div>
        <p class="opportunity-description">${escapeHtml(oppData.description)}</p>
        <div class="opportunity-skills">
            <div class="opportunity-skills-label">Skills You'll Gain</div>
            <div class="skills-tags">
                ${skills.map(s => `<span class="skill-tag">${escapeHtml(s.trim())}</span>`).join('')}
            </div>
        </div>
        <div class="opportunity-footer">
            <span class="applicants-count">${escapeHtml(applicantsCount)}</span>
            <div style="display: flex; gap: 8px; margin-top: 12px;">
                <button class="view-details-btn" style="flex: 1; padding: 8px; border: none; background: #007bff; color: white; border-radius: 4px; cursor: pointer; font-size: 12px;">View</button>
                <button class="edit-opp-btn" style="flex: 1; padding: 8px; border: none; background: #28a745; color: white; border-radius: 4px; cursor: pointer; font-size: 12px;">Edit</button>
                <button class="delete-opp-btn" style="flex: 1; padding: 8px; border: none; background: #dc3545; color: white; border-radius: 4px; cursor: pointer; font-size: 12px;">Delete</button>
            </div>
        </div>
    `;
    
    // View Details
    card.querySelector('.view-details-btn').addEventListener('click', function() {
        openOpportunityDetails(oppData.name, {
            duration: oppData.duration,
            startDate: oppData.start_date,
            description: oppData.description,
            skills: skills,
            applicants: oppData.max_applicants || 0,
            futureOpportunities: oppData.future_opportunities,
            prerequisites: ''
        });
    });
    
    // Edit
    card.querySelector('.edit-opp-btn').addEventListener('click', function() {
        openOpportunityModal(oppData.id);
    });
    
    // Delete
    card.querySelector('.delete-opp-btn').addEventListener('click', function() {
        if (confirm('Are you sure you want to delete this opportunity?')) {
            fetch(`/api/opportunities/${oppData.id}`, {
                method: 'DELETE',
                credentials: 'include'
            })
            .then(res => res.json())
            .then(data => {
                showToast('Opportunity deleted');
                loadOpportunities();
            })
            .catch(err => {
                console.error('Error:', err);
                showToast('Failed to delete opportunity');
            });
        }
    });
    
    const grid = document.querySelector('.opportunities-grid');
    if (grid) grid.appendChild(card);
}
```

#### 5. Update Navigation Handler
In the nav item click handler, when showing the opportunity section, call:

```javascript
if (page === 'opportunity') {
    document.getElementById('opportunitySection').classList.add('active');
    document.getElementById('pageTitle').textContent = 'Opportunity Management';
    loadOpportunities();  // Add this line
}
```

## Summary of Changes

1. ✅ **Already Done**: Login, Signup, Logout, Forgot Password API calls are implemented
2. **TODO**: Update opportunity form to POST to `/api/opportunities`
3. **TODO**: Add `loadOpportunities()` function to fetch from database
4. **TODO**: Add Edit and Delete buttons with proper event handlers
5. **TODO**: Call `loadOpportunities()` when opportunity section is displayed

## Testing

After making these changes:

1. Sign up a new admin account
2. Log in
3. Navigate to "Opportunity Management"
4. Click "Add New Opportunity"
5. Fill in all fields and submit
6. Verify the opportunity appears on the page
7. Click Edit - verify form is pre-filled
8. Click Delete - verify confirmation and deletion
