const priorityLabel: Record<string, string> = {
  high: 'زیاد',
  medium: 'متوسط',
  low: 'پایین',
};
const effortLabel: Record<string, string> = {
  low: 'کم',
  medium: 'متوسط',
  high: 'زیاد',
};

export function buildAuditMarkdown(a: any, r: any) {
  const items = Array.isArray(r?.opportunities) ? r.opportunities : [];
  const selected = items.filter((x: any) => x.priority === 'high').slice(0, 3);
  const mainItems = selected.length ? selected : items.filter((x: any) => x.priority === 'medium').slice(0, 3);
  const optional = items.filter((x: any) => !mainItems.includes(x)).slice(0, 3);
  const pages = a?.result?.crawl?.pages_inspected ?? a?.result?.crawl?.pages?.length ?? 1;
  const out = [
    '# گزارش بررسی وب‌سایت',
    `**آدرس:** ${a?.final_url || a?.submitted_url || 'نامشخص'} · **صفحات بررسی‌شده:** ${pages}`,
    '',
    '## نظر SPECTRA',
    r?.executive_summary || 'برای این سایت هنوز جمع‌بندی قابل اتکایی ثبت نشده است.',
    '',
  ];
  const crawl = a?.result?.crawl;
  if (crawl) {
    out.push(
      '## دامنه و پوشش بررسی', '',
      `- صفحات بررسی‌شده: ${crawl.pages_inspected ?? pages}`,
      `- صفحات ناموفق: ${crawl.pages_failed ?? 0}`,
      `- پیوندهای داخلی کشف‌شده: ${crawl.internal_links_discovered ?? 0}`,
      `- پیوندهای داخلی خراب: ${(crawl.broken_links || []).length}`, '',
    );
    (crawl.pages || []).slice(0, 20).forEach((page: any) => {
      out.push(`- [${page.status === 'completed' ? 'بررسی شد' : 'ناموفق'}] ${page.title || page.url || 'صفحه بدون عنوان'} — ${page.url || ''}${page.http_status ? ` · HTTP ${page.http_status}` : ''}`);
    });
    out.push('');
  }
  const outreach = r?.recommended_outreach;
  if (outreach?.message) {
    out.push('## پیام پیشنهادی لینکدین', '');
    out.push('**نسخه آماده ارسال:**', '', outreach.message, '');
    if (outreach.translation_fa) out.push('**ترجمه فارسی:**', '', outreach.translation_fa, '');
    if (outreach.source_url) out.push(`**صفحه مبنا:** ${outreach.source_url}`, '');
    if (outreach.evidence_quote) out.push(`**شاهد استفاده‌شده:** «${outreach.evidence_quote}»`, '');
  }
  const snapshot = Array.isArray(r?.company_snapshot) ? r.company_snapshot.slice(0, 8) : [];
  if (snapshot.length) {
    out.push('## شناخت شرکت از محتوای عمومی سایت', '');
    snapshot.forEach((item: any) => out.push(
      `- **${item.field || 'اطلاعات شرکت'}:** ${item.claim || ''}`,
      item.supporting_quote ? `  - شاهد متنی: «${item.supporting_quote}»` : '',
      item.source_url ? `  - منبع: ${item.source_url}` : '',
    ));
    out.push('');
  }
  out.push('## مواردی که ارزش رسیدگی دارند', '');
  if (!mainItems.length) out.push('در داده‌های فعلی مشکل با اولویت بالا یا متوسط ثبت نشده است.', '');
  mainItems.forEach((x: any, i: number) => {
    out.push(
      `### ${i + 1}. ${x.title || 'مورد قابل بررسی'}`,
      `**اولویت:** ${priorityLabel[x.priority] || 'نیازمند بررسی'} · **تلاش تقریبی:** ${effortLabel[x.effort] || 'نامشخص'}`,
      '',
      x.evidence || 'شواهد تکمیلی در گزارش ثبت نشده است.',
      '',
      `**اثر تجاری:** ${x.business_implication || 'اثر تجاری این مورد هنوز مشخص نشده است.'}`,
      '',
      `**اقدام پیشنهادی:** ${x.recommended_action || 'برای تعیین اقدام دقیق، این مورد باید بازبینی شود.'}`,
      x.priority_reason ? `**دلیل اولویت:** ${x.priority_reason}` : '',
      x.confidence_reason ? `**مبنای اطمینان:** ${x.confidence_reason}` : '',
      x.outreach_angle ? `**زاویه پیشنهادی برای شروع گفت‌وگو:** ${x.outreach_angle}` : '',
      x.service_fit ? `**تناسب با خدمت:** ${x.service_fit}` : '',
      '',
    );
  });
  if (optional.length) {
    out.push('## موارد اختیاری (اولویت پایین‌تر)', '');
    optional.forEach((x: any) => out.push(`- **${x.title || 'مورد تکمیلی'}** — ${x.priority_reason || 'در مقایسه با موارد بالا اولویت کمتری دارد.'}`));
    out.push('');
  }
  out.push(
    '## قدم بعدی',
    '',
    r?.next_step || (mainItems.length
      ? 'ابتدا مورد اولویت‌دار را بررسی و اصلاح کنید؛ سپس همان بخش را دوباره ارزیابی کنید.'
      : 'برای نتیجه دقیق‌تر، صفحات و شواهد بیشتری بررسی شوند.'),
    '',
    '> این گزارش بر پایه بررسی محدود و غیرفعال صفحات عمومی تهیه شده است؛ جایگزین تست نفوذ، ممیزی کامل دسترس‌پذیری یا Lighthouse نیست.',
  );
  if (typeof r?.visual_summary === 'string' && r.visual_summary.trim()) {
    out.push('**خلاصه بصری:** ' + r.visual_summary.trim(), '');
  }
  if (Array.isArray(r?.visual_strengths) && r.visual_strengths.length) {
    out.push('**نقاط قوت مشاهده‌شده:**');
    r.visual_strengths.slice(0, 3).forEach((item: string) => out.push('- ' + item));
    out.push('');
  }
  const visualItems = Array.isArray(r?.visual_review) ? r.visual_review.slice(0, 5) : [];
  out.push(
    "",
    "## بررسی بصری رابط کاربری",
    "",
    r?.visual_scope || "بررسی بصری بر اساس تصاویر دسکتاپ و موبایل صفحه اصلی انجام شده است.",
    "",
  );
  if (visualItems.length) {
    visualItems.forEach((item: any) => {
      out.push(
        "- **" + (item.observation || "مشاهده بصری") + "**",
        item.viewport ? "  - اندازه صفحه: " + item.viewport : "",
        item.location ? "  - محل: " + item.location : "",
        item.user_impact ? "  - اثر احتمالی: " + item.user_impact : "",
        item.recommendation ? "  - پیشنهاد: " + item.recommendation : "",
        "",
      );
    });
  } else if (r?.visual_review_status === "completed") {
    out.push("در تصاویر بررسی‌شده، مشکل بصری مشخصی با اطمینان کافی ثبت نشد.", "");
  }
  if (Array.isArray(r?.limitations) && r.limitations.length) {
    out.push('## محدودیت‌های این بررسی', '');
    r.limitations.slice(0, 8).forEach((item: string) => out.push('- ' + item));
    out.push('');
  }
  return out.join('\n');
}
