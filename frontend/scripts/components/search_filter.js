import { debounce } from '../utils/debounce.js';
import { ApiClient } from '../api.js';

export class SearchFilterController {
  constructor(onFilterChange) {
    this.onFilterChange = onFilterChange;

    // State
    this.isHybridMode = false;
    this.query = '';
    this.selectedLocation = '';
    this.selectedCategory = '';
    this.selectedExperience = '';
    this.isRemote = null;
    this.minSalary = 0;
    this.sortBy = 'posted_at_desc';
    this.page = 1;

    this.cacheFacetsData = null;

    this.cacheDOMElements();
    this.bindEvents();
  }

  cacheDOMElements() {
    this.searchInput = document.getElementById('search-input');
    this.searchBox = document.getElementById('search-box');
    this.searchBtn = document.getElementById('btn-search');
    this.hybridModeToggle = document.getElementById('search-mode-toggle');
    this.suggestionsDropdown = document.getElementById('suggestions-dropdown');

    this.sortSelect = document.getElementById('sort-by-select');
    this.salarySlider = document.getElementById('salary-range-slider');
    this.salaryDisplay = document.getElementById('salary-val-display');
    this.btnResetFilters = document.getElementById('btn-reset-filters');

    this.locationsContainer = document.getElementById('location-facets-list');
    this.categoriesContainer = document.getElementById('category-facets-list');
    this.experienceContainer = document.getElementById('experience-facets-list');
    this.remoteCheckbox = document.getElementById('filter-remote-only');

    // Mobile Drawer
    this.mobileFilterBtn = document.getElementById('mobile-filter-btn');
    this.filtersSidebar = document.getElementById('filters-sidebar');
    this.drawerOverlay = document.getElementById('drawer-overlay');
  }

  bindEvents() {
    // 1. Debounced Search Input
    const debouncedSearch = debounce(() => {
      this.query = this.searchInput.value.trim();
      this.page = 1;
      this.notifyChange();
    }, 300);

    const debouncedSuggest = debounce(async () => {
      const val = this.searchInput.value.trim();
      if (val.length >= 2 && !this.isHybridMode) {
        const suggestions = await ApiClient.fetchSuggestions(val);
        this.renderSuggestions(suggestions);
      } else {
        this.hideSuggestions();
      }
    }, 200);

    this.searchInput.addEventListener('input', () => {
      debouncedSearch();
      debouncedSuggest();
    });

    this.searchInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        this.hideSuggestions();
        this.query = this.searchInput.value.trim();
        this.page = 1;
        this.notifyChange();
      } else if (e.key === 'Escape') {
        this.hideSuggestions();
      }
    });

    if (this.searchBtn) {
      this.searchBtn.addEventListener('click', () => {
        this.hideSuggestions();
        this.query = this.searchInput.value.trim();
        this.page = 1;
        this.notifyChange();
      });
    }

    // 2. AI Hybrid Search Mode Toggle
    if (this.hybridModeToggle) {
      this.hybridModeToggle.addEventListener('click', () => {
        this.isHybridMode = !this.isHybridMode;
        if (this.isHybridMode) {
          this.hybridModeToggle.classList.add('active');
          this.hybridModeToggle.textContent = 'AI Hybrid Mode: BẬT';
          this.searchBox.classList.add('ai-mode-active');
          this.searchInput.placeholder = 'Nhập mô tả tìm kiếm ngữ nghĩa...';
        } else {
          this.hybridModeToggle.classList.remove('active');
          this.hybridModeToggle.textContent = 'AI Hybrid Search';
          this.searchBox.classList.remove('ai-mode-active');
          this.searchInput.placeholder = 'Tìm kiếm theo vị trí, công nghệ, công ty...';
        }
        this.hideSuggestions();
        this.page = 1;
        this.notifyChange();
      });
    }

    // 3. Sort By
    if (this.sortSelect) {
      this.sortSelect.addEventListener('change', (e) => {
        this.sortBy = e.target.value;
        this.page = 1;
        this.notifyChange();
      });
    }

    // 4. Salary Slider
    if (this.salarySlider) {
      this.salarySlider.addEventListener('input', (e) => {
        const val = parseInt(e.target.value, 10);
        this.minSalary = val;
        this.salaryDisplay.textContent = val > 0 ? `$${val.toLocaleString()}+` : 'Tất cả';
      });

      const debouncedSalaryChange = debounce(() => {
        this.page = 1;
        this.notifyChange();
      }, 350);

      this.salarySlider.addEventListener('change', debouncedSalaryChange);
    }

    // 5. Remote Checkbox
    if (this.remoteCheckbox) {
      this.remoteCheckbox.addEventListener('change', (e) => {
        this.isRemote = e.target.checked ? true : null;
        const parentLabel = this.remoteCheckbox.closest('.filter-checkbox-label');
        if (parentLabel) parentLabel.classList.toggle('active', !!this.isRemote);
        this.page = 1;
        this.notifyChange();
      });
    }

    // 6. Reset Filters
    if (this.btnResetFilters) {
      this.btnResetFilters.addEventListener('click', () => {
        this.resetAllFilters();
      });
    }

    // 7. Click Outside Suggestions
    document.addEventListener('click', (e) => {
      if (this.searchBox && !this.searchBox.contains(e.target)) {
        this.hideSuggestions();
      }
    });

    // 8. Mobile Drawer
    if (this.mobileFilterBtn && this.filtersSidebar && this.drawerOverlay) {
      this.mobileFilterBtn.addEventListener('click', () => {
        this.filtersSidebar.classList.add('drawer-open');
        this.drawerOverlay.classList.add('active');
      });

      this.drawerOverlay.addEventListener('click', () => {
        this.filtersSidebar.classList.remove('drawer-open');
        this.drawerOverlay.classList.remove('active');
      });
    }
  }

  renderSuggestions(suggestions) {
    if (!suggestions || suggestions.length === 0) {
      this.hideSuggestions();
      return;
    }

    this.suggestionsDropdown.innerHTML = suggestions.map(text => `
      <div class="suggestion-item" data-text="${this.escapeHtml(text)}">
        <span>${this.escapeHtml(text)}</span>
      </div>
    `).join('');

    this.suggestionsDropdown.classList.add('open');

    this.suggestionsDropdown.querySelectorAll('.suggestion-item').forEach(item => {
      item.addEventListener('click', () => {
        const selectedText = item.getAttribute('data-text');
        this.searchInput.value = selectedText;
        this.query = selectedText;
        this.hideSuggestions();
        this.page = 1;
        this.notifyChange();
      });
    });
  }

  hideSuggestions() {
    if (this.suggestionsDropdown) {
      this.suggestionsDropdown.classList.remove('open');
      this.suggestionsDropdown.innerHTML = '';
    }
  }

  updateFacets(facets) {
    if (!facets) return;
    this.cacheFacetsData = facets;

    // 1. Locations
    if (facets.locations && this.locationsContainer) {
      this.renderFacetGroup(this.locationsContainer, facets.locations, 'location', this.selectedLocation);
    }

    // 2. Categories
    if (facets.categories && this.categoriesContainer) {
      this.renderFacetGroup(this.categoriesContainer, facets.categories, 'category', this.selectedCategory);
    }

    // 3. Experience Levels
    if (facets.experience_levels && this.experienceContainer) {
      this.renderFacetGroup(this.experienceContainer, facets.experience_levels, 'experience', this.selectedExperience);
    }
  }

  renderFacetGroup(container, dataObj, type, selectedVal) {
    const entries = Object.entries(dataObj).filter(([_, count]) => count > 0);
    if (entries.length === 0) return;

    container.innerHTML = entries.map(([name, count]) => {
      const isChecked = (selectedVal === name);
      return `
        <label class="filter-checkbox-label ${isChecked ? 'active' : ''}">
          <div class="checkbox-left">
            <input type="checkbox" class="filter-checkbox-input" data-facet-type="${type}" value="${this.escapeHtml(name)}" ${isChecked ? 'checked' : ''}>
            <span>${this.escapeHtml(name)}</span>
          </div>
          <span class="facet-count-badge">${count.toLocaleString()}</span>
        </label>
      `;
    }).join('');

    // Attach click listeners with proper toggle (check / uncheck)
    container.querySelectorAll(`input[data-facet-type="${type}"]`).forEach(input => {
      input.addEventListener('change', (e) => {
        const val = input.value;
        const checked = input.checked;

        if (checked) {
          if (type === 'location') this.selectedLocation = val;
          else if (type === 'category') this.selectedCategory = val;
          else if (type === 'experience') this.selectedExperience = val;
        } else {
          if (type === 'location' && this.selectedLocation === val) this.selectedLocation = '';
          else if (type === 'category' && this.selectedCategory === val) this.selectedCategory = '';
          else if (type === 'experience' && this.selectedExperience === val) this.selectedExperience = '';
        }

        this.page = 1;
        this.notifyChange();
        if (this.cacheFacetsData) this.updateFacets(this.cacheFacetsData);
      });
    });
  }

  resetAllFilters() {
    this.query = '';
    this.selectedLocation = '';
    this.selectedCategory = '';
    this.selectedExperience = '';
    this.isRemote = null;
    this.minSalary = 0;
    this.sortBy = 'posted_at_desc';
    this.page = 1;

    if (this.searchInput) this.searchInput.value = '';
    if (this.salarySlider) this.salarySlider.value = 0;
    if (this.salaryDisplay) this.salaryDisplay.textContent = 'Tất cả';
    if (this.remoteCheckbox) {
      this.remoteCheckbox.checked = false;
      const label = this.remoteCheckbox.closest('.filter-checkbox-label');
      if (label) label.classList.remove('active');
    }
    if (this.sortSelect) this.sortSelect.value = 'posted_at_desc';

    if (this.cacheFacetsData) this.updateFacets(this.cacheFacetsData);
    this.notifyChange();
  }

  getFilterParams() {
    return {
      query: this.query || undefined,
      location: this.selectedLocation || undefined,
      category: this.selectedCategory || undefined,
      experience_level: this.selectedExperience || undefined,
      is_remote: this.isRemote,
      min_salary: this.minSalary > 0 ? this.minSalary : undefined,
      sort_by: this.sortBy,
      page: this.page,
      page_size: 20,
    };
  }

  notifyChange() {
    if (this.onFilterChange) {
      this.onFilterChange(this.getFilterParams(), this.isHybridMode);
    }
  }

  escapeHtml(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }
}
