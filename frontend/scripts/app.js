import { ApiClient } from './api.js';
import { SearchFilterController } from './components/search_filter.js';
import { JobRenderer } from './components/job_renderer.js';
import { ModalController } from './components/modal_controller.js';

class App {
  constructor() {
    this.initTheme();
    this.cacheDOMElements();

    this.modalController = new ModalController();
    this.jobRenderer = new JobRenderer(
      this.jobFeedContainer,
      this.feedStatsContainer,
      this.paginationContainer
    );

    this.filterController = new SearchFilterController(
      (params, isHybrid) => this.handleFilterChange(params, isHybrid)
    );

    this.bindGlobalEvents();
    this.initData();
  }

  cacheDOMElements() {
    this.jobFeedContainer = document.getElementById('job-feed-list');
    this.feedStatsContainer = document.getElementById('feed-stats-header');
    this.paginationContainer = document.getElementById('pagination-container');
    this.themeToggleBtn = document.getElementById('theme-toggle-btn');
    this.healthStatusPill = document.getElementById('system-health-pill');
  }

  initTheme() {
    const savedTheme = localStorage.getItem('app-theme') || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
  }

  bindGlobalEvents() {
    if (this.themeToggleBtn) {
      this.themeToggleBtn.addEventListener('click', () => {
        const currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
        const nextTheme = currentTheme === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', nextTheme);
        localStorage.setItem('app-theme', nextTheme);
        this.themeToggleBtn.innerHTML = nextTheme === 'dark' ? '🌙' : '☀️';
      });
    }
  }

  async initData() {
    // 1. Initial skeleton loading
    this.jobRenderer.renderSkeletons(6);

    // 2. Multi-DB Health Check
    this.checkHealth();

    // 3. Fetch Initial Jobs & Facets concurrently
    try {
      const [facetsRes, jobsRes] = await Promise.allSettled([
        ApiClient.fetchFacets(),
        ApiClient.fetchJobs(this.filterController.getFilterParams())
      ]);

      if (facetsRes.status === 'fulfilled' && facetsRes.value) {
        this.filterController.updateFacets(facetsRes.value);
      }

      if (jobsRes.status === 'fulfilled') {
        const { data, latencyMs, cacheStatus } = jobsRes.value;
        this.jobRenderer.renderFeed(
          data.items,
          data.pagination.total,
          latencyMs,
          cacheStatus,
          false,
          data.pagination,
          (newPage) => this.handlePageChange(newPage),
          (jobId) => this.modalController.openJob(jobId)
        );

        if (data.facets && !facetsRes.value) {
          this.filterController.updateFacets(data.facets);
        }
      } else {
        this.jobRenderer.renderEmpty('Không thể kết nối tới máy chủ API backend.');
      }
    } catch (err) {
      this.jobRenderer.renderEmpty('Đã xảy ra lỗi khi tải dữ liệu việc làm.');
    }
  }

  async handleFilterChange(params, isHybridMode) {
    this.jobRenderer.renderSkeletons(5);

    try {
      if (isHybridMode && params.query) {
        // --- Execute AI Hybrid Search RRF ---
        const { data, latencyMs, cacheStatus } = await ApiClient.fetchHybridSearch({
          query: params.query,
          top_k: 20,
          candidate_limit: 100,
          location: params.location,
          category: params.category,
          is_remote: params.is_remote,
          min_salary: params.min_salary,
        });

        this.jobRenderer.renderFeed(
          data.results,
          data.total_candidates,
          latencyMs,
          cacheStatus,
          true,
          null, // Hybrid search returns top ranked list
          null,
          (jobId) => this.modalController.openJob(jobId)
        );
      } else {
        // --- Execute Standard Solr / Postgres Search ---
        const { data, latencyMs, cacheStatus } = await ApiClient.fetchJobs(params);
        this.jobRenderer.renderFeed(
          data.items,
          data.pagination.total,
          latencyMs,
          cacheStatus,
          false,
          data.pagination,
          (newPage) => this.handlePageChange(newPage),
          (jobId) => this.modalController.openJob(jobId)
        );

        if (data.facets) {
          this.filterController.updateFacets(data.facets);
        }
      }
    } catch (err) {
      this.jobRenderer.renderEmpty('Lỗi tìm kiếm: ' + err.message);
    }
  }

  handlePageChange(newPage) {
    this.filterController.page = newPage;
    window.scrollTo({ top: 350, behavior: 'smooth' });
    this.filterController.notifyChange();
  }

  async checkHealth() {
    const health = await ApiClient.fetchHealth();
    if (health && this.healthStatusPill) {
      const allHealthy = Object.values(health.services || {}).every(s => s.status === 'healthy');
      if (allHealthy) {
        this.healthStatusPill.innerHTML = `
          <span class="status-dot"></span>
          <span>Hạ tầng Multi-DB (Postgres, Solr, Redis, Mongo): <b>Online</b></span>
        `;
      }
    }
  }
}

// Bootstrap on DOM Ready
document.addEventListener('DOMContentLoaded', () => {
  window.app = new App();
});
