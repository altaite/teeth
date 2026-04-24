import os
import re

def sort_key(filename):
    match = re.search(r'SL[XYZ]([+-])(\d+)', filename)
    if match:
        sign = -1 if match.group(1) == '-' else 1
        val = int(match.group(2))
        return sign * val
    return 0

def get_images(directory):
    files = [f for f in os.listdir(directory) if f.endswith('.png')]
    categories = {'SLX': [], 'SLY': [], 'SLZ': []}
    for f in files:
        prefix = f[:3]
        if prefix in categories:
            categories[prefix].append(f)
    
    for k in categories:
        categories[k].sort(key=sort_key)
    return categories

html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>X-ray CBCT Slices Presentation</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: #121212;
            color: #e0e0e0;
            margin: 0;
            padding: 20px;
        }}
        h1, h2, h3 {{
            color: #ffffff;
            border-bottom: 1px solid #333;
            padding-bottom: 10px;
        }}
        .set-section {{
            margin-bottom: 50px;
        }}
        .axis-section {{
            margin-bottom: 30px;
        }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
            gap: 0px;
            margin-top: 15px;
            border-top: 1px solid #333;
            border-left: 1px solid #333;
        }}
        .grid-item {{
            background-color: #1e1e1e;
            text-align: center;
            border-right: 1px solid #333;
            border-bottom: 1px solid #333;
            cursor: zoom-in;
            box-sizing: border-box;
        }}
        img {{
            width: 100%;
            height: auto;
            display: block;
            image-rendering: pixelated;
        }}
        .label {{
            font-size: 10px;
            padding: 4px;
            color: #888;
            background: #000;
        }}
        #preview-window {{
            position: fixed;
            display: none;
            z-index: 10000;
            background: #000;
            border: 2px solid #007bff;
            box-shadow: 0 0 50px rgba(0,0,0,0.9);
            pointer-events: none; /* Don't interfere with mouse events on grid */
            image-rendering: pixelated;
        }}
        #preview-window img {{
            width: 100%;
            height: 100%;
            object-fit: contain;
        }}
        .controls {{
            position: fixed;
            top: 20px;
            right: 20px;
            background: rgba(0,0,0,0.8);
            padding: 10px;
            border-radius: 8px;
            border: 1px solid #444;
            z-index: 1000;
            font-size: 12px;
        }}
        .download-container {{
            margin: 15px 0 30px 0;
            display: flex;
            align-items: center;
            gap: 15px;
            background: #1e1e1e;
            padding: 10px 18px;
            border-radius: 6px;
            border: 1px solid #333;
            width: fit-content;
        }}
        .download-btn {{
            background: #007bff;
            color: white;
            padding: 8px 16px;
            border-radius: 4px;
            text-decoration: none;
            font-weight: 600;
            font-size: 13px;
            transition: background 0.2s;
        }}
        .download-btn:hover {{
            background: #0056b3;
        }}
        .download-info {{
            color: #888;
            font-size: 13px;
        }}
    </style>

</head>
<body>
    <div class="controls">
        Zoom: <span id="scale-val">None</span>
    </div>
    <div id="preview-window">
        <img id="preview-img" src="" alt="Preview">
    </div>
    <h1>X-ray CBCT Slices</h1>
    <div style="background: #1e1e1e; padding: 20px; border-radius: 8px; border: 1px solid #333; margin-bottom: 30px; font-size: 15px; color: #ccc;">
        <strong>How to view:</strong><br>
        • <strong>Left Click:</strong> Click any image to see a larger view. Click again to zoom in further.<br>
        • <strong>Right Click:</strong> Close the enlarged view.
    </div>
    {content}

    <script>
        let currentMultiplier = 0;
        const scaleDisplay = document.getElementById('scale-val');
        const previewWindow = document.getElementById('preview-window');
        const previewImg = document.getElementById('preview-img');

        function updatePreviewPos(e, size) {{
            const margin = 15;
            const vw = window.innerWidth;
            const vh = window.innerHeight;
            const mouseX = e.clientX;
            const mouseY = e.clientY;

            const spaceRight = vw - mouseX - margin;
            const spaceLeft = mouseX - margin;
            const spaceBottom = vh - mouseY - margin;
            const spaceTop = mouseY - margin;

            let x, y;
            if (spaceRight >= spaceLeft) {{
                x = mouseX + margin;
            }} else {{
                x = mouseX - size - margin;
            }}

            if (spaceBottom >= spaceTop) {{
                y = mouseY + margin;
            }} else {{
                y = mouseY - size - margin;
            }}

            x = Math.max(margin, Math.min(x, vw - size - margin));
            y = Math.max(margin, Math.min(y, vh - size - margin));

            previewWindow.style.left = x + 'px';
            previewWindow.style.top = y + 'px';
        }}

        document.querySelectorAll('.grid-item').forEach(item => {{
            const img = item.querySelector('img');
            
            item.addEventListener('mouseenter', (e) => {{
                if (currentMultiplier > 0) {{
                    previewImg.src = img.src;
                }}
            }});

            item.addEventListener('mousedown', (e) => {{
                if (e.button === 0) {{ // Left Click
                    if (currentMultiplier === 0) {{
                        currentMultiplier = 3;
                    }} else {{
                        currentMultiplier += 1;
                    }}
                    
                    const rect = item.getBoundingClientRect();
                    const size = rect.width * currentMultiplier;
                    
                    previewImg.src = img.src;
                    previewWindow.style.display = 'block';
                    previewWindow.style.width = size + 'px';
                    previewWindow.style.height = size + 'px';
                    scaleDisplay.textContent = currentMultiplier + 'x';
                    updatePreviewPos(e, size);
                }} else if (e.button === 2) {{ // Right Click
                    currentMultiplier = 0;
                    previewWindow.style.display = 'none';
                    scaleDisplay.textContent = 'None';
                }}
            }});

            item.addEventListener('mousemove', (e) => {{
                if (currentMultiplier > 0) {{
                    const rect = item.getBoundingClientRect();
                    const size = rect.width * currentMultiplier;
                    updatePreviewPos(e, size);
                }}
            }});

            item.addEventListener('contextmenu', (e) => {{
                e.preventDefault();
            }});
        }});
    </script>
</body>
</html>
"""

set_data = {
    '1_png': {
        'title': '4/7/2026 | Tooth #14 Pre-Op CBCT: Previous RCT & Symptomatic Apical Periodontitis',
        'download_url': 'https://drive.google.com/file/d/1vXyyNpGi9AM5xXGoBxZlRYIl9dNYsCg9/view?usp=sharing',
        'info': 'Original full DICOM dataset (includes ODViewer)'
    },
    '2_png': {
        'title': '4/14/2026 | Tooth #14 Interim CBCT: 4-Canal Re-treatment (MB2 Located, DB/P Patency) & Ca(OH)2 Seal',
        'download_url': 'https://drive.google.com/file/d/1uP9HiXabA-dEogt7eHNu2JKI4D9aCLv8/view?usp=sharing',
        'info': 'Original full DICOM dataset (includes ODViewer)'
    }
}

content = ""
for set_name in ['1_png', '2_png']:
    data = set_data.get(set_name)
    if data:
        content += f'''
        <div class="set-section">
            <h2>{data['title']}</h2>
            <div class="download-container">
                <a href="{data['download_url']}" target="_blank" class="download-btn">Download Full DICOM Dataset</a>
                <span class="download-info">{data['info']}</span>
            </div>
        '''
    else:
        content += f'<div class="set-section"><h2>Set {set_name.split("_")[0]}</h2>'
    imgs = get_images(set_name)
    for axis in ['SLX', 'SLY', 'SLZ']:
        axis_name = {"SLX": "X-Axis (Sagittal/Coronal)", "SLY": "Y-Axis (Sagittal/Coronal)", "SLZ": "Z-Axis (Axial)"}.get(axis, axis)
        content += f'<div class="axis-section"><h3>{axis_name}</h3><div class="grid">'
        for img in imgs[axis]:
            path = os.path.join(set_name, img)
            label = img.replace('.png', '')
            content += f'<div class="grid-item"><img src="{path}" alt="{label}" loading="lazy"><div class="label">{label}</div></div>'
        content += '</div></div>'
    content += '</div>'

with open('presentation.html', 'w') as f:
    f.write(html_template.format(content=content))

print("presentation.html generated successfully.")
