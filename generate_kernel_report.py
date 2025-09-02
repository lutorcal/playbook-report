import json
import csv
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML

# Cargar datos
with open('data.json', encoding='utf-8') as f:
    data = json.load(f)

running_latest = 0
running_older = 0

for host in data:
    installed = host["installed_kernels"]
    latest = sorted(installed)[-1]
    host["latest_installed_kernel"] = latest
    host["running_is_latest"] = (host["running_kernel"] == latest)
    if host["running_is_latest"]:
        running_latest += 1
    else:
        running_older += 1

logo_url = "https://via.placeholder.com/150x60?text=LOGO"

env = Environment(loader=FileSystemLoader('.'))
template = env.get_template('template_kernel_report.html.j2')
html_output = template.render(
    hosts=data,
    summary={
        "running_latest": running_latest,
        "running_older": running_older
    },
    logo_url=logo_url
)

# Guardar HTML
with open('kernel_report.html', 'w', encoding='utf-8') as f:
    f.write(html_output)
print("✅ HTML generado: kernel_report.html")

# Generar PDF
HTML(string=html_output).write_pdf('kernel_report.pdf')
print("✅ PDF generado: kernel_report.pdf")

# Guardar CSV
with open('kernel_report.csv', 'w', newline='', encoding='utf-8') as f:
    fields = ['host', 'running_kernel', 'latest_installed_kernel', 'is_running_latest', 'uptime_days', 'installed_kernels']
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    for h in data:
        writer.writerow({
            'host': h['name'],
            'running_kernel': h['running_kernel'],
            'latest_installed_kernel': h['latest_installed_kernel'],
            'is_running_latest': 'Sí' if h['running_is_latest'] else 'No',
            'uptime_days': h['uptime_days'],
            'installed_kernels': ', '.join(h['installed_kernels'])
        })
print("✅ CSV generado: kernel_report.csv")
