/**
 * API Client communicating with FastAPI Backend
 */

const API_BASE_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
  ? 'http://localhost:8000/api/v1'
  : '/api/v1';

export class ApiClient {
  /**
   * Search and filter jobs with Solr & PostgreSQL fallback.
   */
  static async fetchJobs(params = {}) {
    const queryParams = new URLSearchParams();
    if (params.query) queryParams.append('query', params.query);
    if (params.location) queryParams.append('location', params.location);
    if (params.category) queryParams.append('category', params.category);
    if (params.experience_level) queryParams.append('experience_level', params.experience_level);
    if (params.is_remote !== null && params.is_remote !== undefined) {
      queryParams.append('is_remote', params.is_remote);
    }
    if (params.min_salary) queryParams.append('min_salary', params.min_salary);
    if (params.max_salary) queryParams.append('max_salary', params.max_salary);
    if (params.sort_by) queryParams.append('sort_by', params.sort_by);
    if (params.page) queryParams.append('page', params.page);
    if (params.page_size) queryParams.append('page_size', params.page_size || 20);

    const start = performance.now();
    const url = `${API_BASE_URL}/jobs?${queryParams.toString()}`;
    const response = await fetch(url);
    const latencyMs = performance.now() - start;

    if (!response.ok) {
      throw new Error(`Failed to fetch jobs: ${response.statusText}`);
    }

    const cacheStatus = response.headers.get('X-Cache-Status') || 'MISS';
    const serverProcessTime = response.headers.get('X-Process-Time');
    const data = await response.json();

    return {
      data,
      latencyMs: Math.round(latencyMs * 10) / 10,
      cacheStatus,
      serverProcessTime,
    };
  }

  /**
   * Execute Two-Stage AI Hybrid Search (Solr BM25 + Vector RRF k=60).
   */
  static async fetchHybridSearch(payload = {}) {
    const start = performance.now();
    const response = await fetch(`${API_BASE_URL}/jobs/hybrid-search`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const latencyMs = performance.now() - start;

    if (!response.ok) {
      throw new Error(`Hybrid search failed: ${response.statusText}`);
    }

    const cacheStatus = response.headers.get('X-Cache-Status') || 'MISS';
    const data = await response.json();
    return {
      data,
      cacheStatus,
      latencyMs: Math.round(latencyMs * 10) / 10,
    };
  }

  /**
   * Fetch aggregated search facets.
   */
  static async fetchFacets() {
    try {
      const response = await fetch(`${API_BASE_URL}/jobs/facets`);
      if (!response.ok) return null;
      return await response.json();
    } catch (e) {
      console.warn('Could not load dynamic facets from backend:', e);
      return null;
    }
  }

  /**
   * Fetch search auto-complete prefix suggestions.
   */
  static async fetchSuggestions(prefix) {
    if (!prefix || prefix.trim().length < 2) return [];
    try {
      const response = await fetch(`${API_BASE_URL}/jobs/suggestions?prefix=${encodeURIComponent(prefix)}&limit=6`);
      if (!response.ok) return [];
      return await response.json();
    } catch (e) {
      return [];
    }
  }

  /**
   * Fetch 3NF detailed view of a job listing.
   */
  static async fetchJobDetail(jobId) {
    const start = performance.now();
    const response = await fetch(`${API_BASE_URL}/jobs/${jobId}`);
    const latencyMs = performance.now() - start;

    if (!response.ok) {
      throw new Error(`Failed to load job details: ${response.statusText}`);
    }

    const cacheStatus = response.headers.get('X-Cache-Status') || 'MISS';
    const data = await response.json();
    return {
      data,
      cacheStatus,
      latencyMs: Math.round(latencyMs * 10) / 10,
    };
  }

  /**
   * Fetch multi-DB operational health metrics.
   */
  static async fetchHealth() {
    try {
      const response = await fetch(`${API_BASE_URL}/health`);
      if (!response.ok) return null;
      return await response.json();
    } catch (e) {
      return null;
    }
  }
}
