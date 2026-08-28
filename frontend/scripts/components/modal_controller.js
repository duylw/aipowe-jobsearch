import { ApiClient } from '../api.js';

export class ModalController {
  constructor() {
    this.dialog = document.getElementById('job-detail-dialog');
    this.contentContainer = document.getElementById('modal-dynamic-content');
    this.setupListeners();
  }

  setupListeners() {
    if (!this.dialog) return;

    // Close on click outside modal content
    this.dialog.addEventListener('click', (e) => {
      const rect = this.dialog.getBoundingClientRect();
      const isInDialog = (
        rect.top <= e.clientY &&
        e.clientY <= rect.top + rect.height &&
        rect.left <= e.clientX &&
        e.clientX <= rect.left + rect.width
      );
      if (!isInDialog) {
        this.close();
      }
    });

    // Close button
    document.addEventListener('click', (e) => {
      if (e.target.closest('.modal-close-btn')) {
        this.close();
      }
    });
  }

  async openJob(jobId) {
    if (!this.dialog) return;
    this.dialog.showModal();
    document.body.style.overflow = 'hidden';

    // Show Skeleton Loader in modal
    this.contentContainer.innerHTML = `
      <div class="skeleton-card" style="border:none; padding: 1rem 0;">
        <div class="skeleton-line skeleton-title" style="width: 70%; height: 28px;"></div>
        <div class="skeleton-line skeleton-company" style="width: 40%;"></div>
        <div class="skeleton-line skeleton-chips" style="width: 100%; height: 60px; margin-top: 1rem;"></div>
        <div class="skeleton-line" style="width: 100%; height: 120px; margin-top: 1rem;"></div>
      </div>
    `;

    try {
      const { data: job, cacheStatus, latencyMs } = await ApiClient.fetchJobDetail(jobId);
      this.renderDetail(job, cacheStatus, latencyMs);
    } catch (err) {
      this.contentContainer.innerHTML = `
        <div style="text-align: center; padding: 2rem; color: var(--color-danger);">
          <h3>Không thể tải chi tiết công việc</h3>
          <p style="color: var(--text-secondary); margin-top: 0.5rem;">${err.message}</p>
        </div>
      `;
    }
  }

  close() {
    if (!this.dialog) return;
    this.dialog.close();
    document.body.style.overflow = '';
  }

  renderDetail(job, cacheStatus, latencyMs) {
    const salaryText = (job.min_salary || job.max_salary)
      ? `$${job.min_salary?.toLocaleString() || '0'} - $${job.max_salary?.toLocaleString() || 'Thỏa thuận'} ${job.currency || 'USD'}`
      : 'Thỏa thuận';

    const postedDate = job.posted_at ? new Date(job.posted_at).toLocaleDateString('vi-VN', {
      year: 'numeric', month: 'short', day: 'numeric'
    }) : 'Mới đăng';

    const cacheBadgeClass = cacheStatus === 'HIT' ? 'badge-cache-hit' : 'badge-cache-miss';
    const cacheBadgeText = cacheStatus === 'HIT' ? `Cache HIT (${latencyMs}ms)` : `Cache MISS (${latencyMs}ms)`;

    const skillsHtml = (job.skills || []).map(s => `<span class="skill-chip">${this.escapeHtml(s.name || s)}</span>`).join('');
    
    // Website / Posting URL
    const targetUrl = job.source_url || job.company?.website || '#';
    const hasValidUrl = targetUrl && targetUrl !== '#';

    this.contentContainer.innerHTML = `
      <button class="modal-close-btn" aria-label="Close modal">&times;</button>
      
      <h2 class="modal-job-title">${this.escapeHtml(job.title)}</h2>
      
      <div class="modal-company-row">
        <span class="company-name">${this.escapeHtml(job.company?.name || 'Doanh nghiệp ẩn danh')}</span>
        <span>•</span>
        <span>${this.escapeHtml(job.location || 'Remote')}</span>
        ${hasValidUrl ? `<span>•</span> <a href="${targetUrl}" target="_blank" rel="noopener noreferrer" class="modal-company-link">Xem Website Tuyển Dụng &rarr;</a>` : ''}
      </div>

      <div class="modal-meta-grid">
        <div>
          <div class="meta-item-label">Mức Lương</div>
          <div class="meta-item-value" style="color: var(--color-success);">${salaryText}</div>
        </div>
        <div>
          <div class="meta-item-label">Cấp Bậc</div>
          <div class="meta-item-value">${job.experience_level || 'Middle'}</div>
        </div>
        <div>
          <div class="meta-item-label">Hình Thức</div>
          <div class="meta-item-value">${job.employment_type || 'Full-time'} ${job.is_remote ? '(Remote)' : ''}</div>
        </div>
        <div>
          <div class="meta-item-label">Ngày Đăng</div>
          <div class="meta-item-value">${postedDate}</div>
        </div>
      </div>

      <div style="margin-bottom: 1.5rem;">
        <span class="badge ${cacheBadgeClass}">${cacheBadgeText}</span>
      </div>

      <h3 class="modal-section-title">Kỹ Năng Yêu Cầu</h3>
      <div class="skills-chips-list" style="margin-bottom: 1.5rem;">
        ${skillsHtml || '<span style="color: var(--text-muted);">Không yêu cầu cụ thể</span>'}
      </div>

      <h3 class="modal-section-title">Mô Tả Công Việc</h3>
      <div class="modal-body-text">${this.escapeHtml(job.description || 'Chưa có mô tả chi tiết.')}</div>

      ${job.requirements ? `
        <h3 class="modal-section-title" style="margin-top: 1.5rem;">Yêu Cầu Ứng Viên</h3>
        <div class="modal-body-text">${this.escapeHtml(job.requirements)}</div>
      ` : ''}

      ${hasValidUrl ? `
        <div class="modal-footer-action">
          <a href="${targetUrl}" target="_blank" rel="noopener noreferrer" class="btn-apply" style="text-decoration:none; display:inline-block; text-align:center;">
            Mở Trang Tuyển Dụng Gốc &rarr;
          </a>
        </div>
      ` : ''}
    `;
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
