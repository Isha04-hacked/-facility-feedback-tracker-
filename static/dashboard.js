const seen = new Set(window.facility.ids);
const nextStatus = { 'New': 'In Progress', 'In Progress': 'Resolved' };
function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
}
function hidden(form, name, value) {
    const input = element('input'); input.type = 'hidden'; input.name = name; input.value = value; form.append(input);
}
async function refresh() {
    try {
        const response = await fetch(window.facility.url, {cache: 'no-store'});
        if (!response.ok || response.redirected) throw Error('Session expired');
        const reports = await response.json();
        const added = reports.filter(r => !seen.has(r.id));
        if (added.length) document.querySelector('#alert').textContent = `${added.length} new report(s) received.`;
        reports.forEach(r => seen.add(r.id));
        const list = document.querySelector('#reports');
        // Avoid replacing a button while a staff member is using the keyboard.
        if (list.contains(document.activeElement)) return;
        ['New','In Progress','Resolved'].forEach((status, i) => {
            document.getElementById(['new-count','progress-count','resolved-count'][i]).textContent = reports.filter(r => r.status === status).length;
        });
        list.replaceChildren();
        if (!reports.length) list.append(element('p','No reports yet.'));
        for (const r of reports) {
            const article = element('article', undefined, 'report'), details = element('div');
            details.append(element('h3', `${r.location} · ${r.category}`), element('small',r.id), element('p',r.description), element('span',r.status,'status'));
            article.append(details);
            if (nextStatus[r.status]) {
                const form = element('form'); form.method = 'post'; form.action = '/status/' + encodeURIComponent(r.id);
                hidden(form,'csrf',window.facility.csrf); hidden(form,'expected',r.status);
                form.append(element('button',nextStatus[r.status])); article.append(form);
            }
            list.append(article);
        }
    } catch (error) { document.querySelector('#alert').textContent = 'Could not refresh. Reload the dashboard if needed.'; }
}
setInterval(refresh, 5000);
