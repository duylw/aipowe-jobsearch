export class JobRenderer {
  constructor(feedContainer, statsContainer, paginationContainer) {
    this.feedContainer = feedContainer;
    this.statsContainer = statsContainer;
    this.paginationContainer = paginationContainer;
  }

  renderSkeletons(count = 5) {
    this.statsContainer.innerHTML = `
      <div class="feed-stats-left">
        <span class="total-count-text" style="color: var(--text-muted);">Đang tìm kiếm...</span>
      </div>
    `;

    const skeletonsHtml = Array(count).fill(0).map(() => `
      <div class="skeleton-card">
        <div class="skeleton-line skeleton-title"></div>
        <div class="skeleton-line skeleton-company"></div>
        <div class="skeleton-line skeleton-chips"></div>
        <div class="skeleton-line" style="width: 30%;"></div>
      </div>
    `).join('');

    this.feedContainer.innerHTML = skeletonsHtml;
    this.paginationContainer.innerHTML = '';
  }

  renderEmpty(message = "Không tìm thấy việc làm phù hợp với tiêu chí của bạn.") {
    this.statsContainer.innerHTML = `
      <div class="feed-stats-left">
        <span class="total-count-text">0 việc làm</span>
      </div>
    `;
    this.feedContainer.innerHTML = `
      <div class="glass-panel" style="text-align: center; padding: 4rem 2rem;">
        <h3 style="font-size: 1.2rem; font-family: var(--font-display); margin-bottom: 0.5rem;">${message}</h3>
        <p style="color: var(--text-muted); font-size: 0.9rem;">Hãy thử xóa bớt bộ lọc hoặc tìm kiếm với từ khóa khác.</p>
      </div>
    `;
    this.paginationContainer.innerHTML = '';
  }

  renderFeed(jobs, totalCount, latencyMs, cacheStatus, isHybridMode, pagination, onPageChange, onJobClick) {
    // 1. Stats Bar
    const engineName = isHybridMode ? 'AI Hybrid RRF' : 'Solr Search';
    const cachePillClass = cacheStatus === 'HIT' ? 'badge-cache-hit' : 'badge-cache-miss';
    const cachePillText = cacheStatus === 'HIT' ? `Cache HIT (${latencyMs}ms)` : `Cache MISS (${latencyMs}ms)`;

    this.statsContainer.innerHTML = `
      <div class="feed-stats-left">
        <span class="total-count-text">${totalCount.toLocaleString()} việc làm</span>
        <span class="latency-metric-badge">${engineName}</span>
        <span class="badge ${cachePillClass}">${cachePillText}</span>
      </div>
    `;

    if (!jobs || jobs.length === 0) {
      this.renderEmpty();
      return;
    }

    // 2. Render Cards
    this.feedContainer.innerHTML = jobs.map((job, idx) => {
      const salaryText = (job.min_salary || job.max_salary)
        ? `$${job.min_salary?.toLocaleString() || '0'} - $${job.max_salary?.toLocaleString() || 'Thỏa thuận'}`
        : 'Thỏa thuận';

      const relativeTime = job.posted_at ? this.getRelativeTime(job.posted_at) : 'Mới đăng';
      const skillsHtml = (job.skills || []).slice(0, 5).map(s => `<span class="skill-chip">${this.escapeHtml(s)}</span>`).join('');
      const highlightAiClass = (isHybridMode && idx < 3) ? 'highlight-ai' : '';

      const rrfBadgeHtml = isHybridMode && job.rrf_score ? `
        <span class="badge badge-rrf" title="Reciprocal Rank Fusion Score (k=60)">
          RRF: ${job.rrf_score.toFixed(4)}
          ${job.semantic_similarity ? ` • Match: ${Math.round(job.semantic_similarity * 100)}%` : ''}
        </span>
      ` : '';

      return `
        <article class="job-card ${highlightAiClass}" data-job-id="${job.id}">
          <div class="job-card-header">
            <div class="job-title-row">
              <h3 class="job-card-title">${this.escapeHtml(job.title)}</h3>
              <div class="job-card-company-info">
                <span class="company-name">${this.escapeHtml(job.company_name)}</span>
                <span>•</span>
                <span>${this.escapeHtml(job.location)}</span>
              </div>
            </div>
            ${job.is_remote ? '<span class="badge badge-remote">Remote</span>' : ''}
          </div>

          <div class="job-meta-row">
            <span class="salary-tag">${salaryText}</span>
            <span>•</span>
            <span style="font-size: 0.85rem; color: var(--text-secondary);">${job.experience_level || 'Middle'}</span>
            <span>•</span>
            <span style="font-size: 0.85rem; color: var(--text-secondary);">${job.employment_type || 'Full-time'}</span>
          </div>

          <div class="skills-chips-list">
            ${skillsHtml}
          </div>

          <div class="job-card-footer">
            <span>${relativeTime}</span>
            <div class="badges-right-group">
              ${rrfBadgeHtml}
            </div>
          </div>
        </article>
      `;
    }).join('');

    // Attach Click Events to Cards
    this.feedContainer.querySelectorAll('.job-card').forEach(card => {
      card.addEventListener('click', () => {
        const jobId = card.getAttribute('data-job-id');
        if (jobId && onJobClick) {
          onJobClick(jobId);
        }
      });
    });

    // 3. Render Pagination
    if (pagination && pagination.total_pages > 1) {
      this.renderPagination(pagination, onPageChange);
    } else {
      this.paginationContainer.innerHTML = '';
    }
  }

  renderPagination(pagination, onPageChange) {
    const { page, total_pages, has_prev, has_next } = pagination;

    let buttonsHtml = `
      <button class="btn-page" id="btn-prev-page" ${!has_prev ? 'disabled' : ''}>Trước</button>
    `;

    const startPage = Math.max(1, page - 2);
    const endPage = Math.min(total_pages, startPage + 4);

    for (let p = startPage; p <= endPage; p++) {
      buttonsHtml += `
        <button class="btn-page ${p === page ? 'active' : ''}" data-page="${p}">${p}</button>
      `;
    }

    buttonsHtml += `
      <button class="btn-page" id="btn-next-page" ${!has_next ? 'disabled' : ''}>Sau</button>
    `;

    this.paginationContainer.innerHTML = buttonsHtml;

    this.paginationContainer.querySelectorAll('.btn-page[data-page]').forEach(btn => {
      btn.addEventListener('click', () => {
        const targetPage = parseInt(btn.getAttribute('data-page'), 10);
        if (targetPage !== page && onPageChange) {
          onPageChange(targetPage);
        }
      });
    });

    const prevBtn = this.paginationContainer.querySelector('#btn-prev-page');
    if (prevBtn) {
      prevBtn.addEventListener('click', () => onPageChange(page - 1));
    }

    const nextBtn = this.paginationContainer.querySelector('#btn-next-page');
    if (nextBtn) {
      nextBtn.addEventListener('click', () => onPageChange(page + 1));
    }
  }

  getRelativeTime(isoString) {
    try {
      const date = new Date(isoString);
      const diffSecs = Math.floor((new Date() - date) / 1000);
      if (diffSecs < 60) return 'Vừa xong';
      const diffMins = Math.floor(diffSecs / 60);
      if (diffMins < 60) return `${diffMins} phút trước`;
      const diffHours = Math.floor(diffMins / 60);
      if (diffHours < 24) return `${diffHours} giờ trước`;
      const diffDays = Math.floor(diffHours / 24);
      if (diffDays < 30) return `${diffDays} ngày trước`;
      return date.toLocaleDateString('vi-VN');
    } catch {
      return 'Mới đăng';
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
