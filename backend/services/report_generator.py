"""
📄 REPORT GENERATOR v2.0 - PDF Generation
==========================================
Génère des rapports PDF professionnels à partir de contenu Markdown.
Utilise WeasyPrint pour une conversion de qualité.
"""

import os
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import tempfile

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Génère des rapports PDF professionnels."""
    
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
        logger.info("📄 Report Generator v2.0 initialized")
    
    def generate_pdf(self, markdown_content: str, title: str = "Rapport WikiAsk") -> Dict[str, Any]:
        """
        Génère un PDF à partir du contenu Markdown.
        
        Args:
            markdown_content: Contenu en Markdown
            title: Titre du rapport
            
        Returns:
            {success: bool, pdf_bytes: bytes, filename: str, size_kb: float}
        """
        try:
            # Essayer d'utiliser markdown2 + weasyprint
            return self._generate_with_weasyprint(markdown_content, title)
        except ImportError:
            logger.warning("WeasyPrint not available, trying fpdf2...")
            try:
                return self._generate_with_fpdf(markdown_content, title)
            except ImportError:
                logger.error("No PDF library available (weasyprint or fpdf2)")
                return self._generate_fallback_html(markdown_content, title)
    
    def _generate_with_weasyprint(self, markdown_content: str, title: str) -> Dict[str, Any]:
        """Génère le PDF avec WeasyPrint (meilleure qualité)."""
        import markdown2
        from weasyprint import HTML, CSS
        
        # Convertir Markdown en HTML
        html_body = markdown2.markdown(
            markdown_content,
            extras=["tables", "fenced-code-blocks", "header-ids", "strike", "task_list"]
        )
        
        # Style CSS professionnel
        css_style = self._get_professional_css()
        
        # HTML complet
        html_content = f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>{css_style}</style>
</head>
<body>
    <header>
        <div class="logo">WikiAsk</div>
        <div class="date">{datetime.now().strftime('%d/%m/%Y à %H:%M')}</div>
    </header>
    <main>
        <h1 class="main-title">{title}</h1>
        {html_body}
    </main>
    <footer>
        <p>Généré par WikiAsk - Moteur de recherche IA</p>
        <p>wikiask.io</p>
    </footer>
</body>
</html>"""
        
        # Générer le PDF
        html = HTML(string=html_content)
        pdf_bytes = html.write_pdf()
        
        # Nom du fichier
        safe_title = "".join(c for c in title[:30] if c.isalnum() or c in " -_").strip()
        filename = f"wikiask_{safe_title.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
        
        return {
            "success": True,
            "pdf_bytes": pdf_bytes,
            "filename": filename,
            "size_kb": round(len(pdf_bytes) / 1024, 1)
        }
    
    def _generate_with_fpdf(self, markdown_content: str, title: str) -> Dict[str, Any]:
        """Génère le PDF avec FPDF2 (fallback)."""
        from fpdf import FPDF
        import re
        
        class PDF(FPDF):
            def header(self):
                self.set_font('Helvetica', 'B', 12)
                self.cell(0, 10, 'WikiAsk Report', border=False, new_x="LMARGIN", new_y="NEXT", align='C')
                self.ln(5)
            
            def footer(self):
                self.set_y(-15)
                self.set_font('Helvetica', 'I', 8)
                self.cell(0, 10, f'Page {self.page_no()}', align='C')
        
        pdf = PDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        
        # Titre
        pdf.set_font('Helvetica', 'B', 16)
        pdf.multi_cell(0, 10, title)
        pdf.ln(10)
        
        # Contenu (simplifié)
        pdf.set_font('Helvetica', '', 11)
        
        # Nettoyer le markdown
        clean_text = markdown_content
        clean_text = re.sub(r'^#{1,6}\s+(.+)$', r'\n\1\n', clean_text, flags=re.MULTILINE)
        clean_text = re.sub(r'\*\*(.+?)\*\*', r'\1', clean_text)
        clean_text = re.sub(r'\*(.+?)\*', r'\1', clean_text)
        clean_text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', clean_text)
        clean_text = re.sub(r'```[\s\S]*?```', '', clean_text)
        
        # Encoder en latin-1 avec remplacement
        try:
            pdf.multi_cell(0, 6, clean_text.encode('latin-1', 'replace').decode('latin-1'))
        except:
            pdf.multi_cell(0, 6, clean_text[:5000])
        
        pdf_bytes = pdf.output()
        
        safe_title = "".join(c for c in title[:30] if c.isalnum() or c in " -_").strip()
        filename = f"wikiask_{safe_title.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
        
        return {
            "success": True,
            "pdf_bytes": bytes(pdf_bytes),
            "filename": filename,
            "size_kb": round(len(pdf_bytes) / 1024, 1)
        }
    
    def _generate_fallback_html(self, markdown_content: str, title: str) -> Dict[str, Any]:
        """Fallback : retourne un HTML stylé si aucune lib PDF disponible."""
        try:
            import markdown2
            html_body = markdown2.markdown(markdown_content, extras=["tables", "fenced-code-blocks"])
        except:
            html_body = f"<pre>{markdown_content}</pre>"
        
        html_content = f"""<!DOCTYPE html>
<html>
<head><title>{title}</title><style>{self._get_professional_css()}</style></head>
<body><h1>{title}</h1>{html_body}</body>
</html>"""
        
        return {
            "success": False,
            "error": "PDF libraries not available, HTML fallback provided",
            "html_content": html_content,
            "pdf_bytes": html_content.encode('utf-8'),
            "filename": f"{title.replace(' ', '_')}.html",
            "size_kb": round(len(html_content) / 1024, 1)
        }
    
    def _get_professional_css(self) -> str:
        """Retourne le CSS professionnel pour le rapport."""
        return """
        @page {
            size: A4;
            margin: 2cm;
            @bottom-center {
                content: counter(page) " / " counter(pages);
            }
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 100%;
        }
        
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 1rem;
            border-bottom: 2px solid #3b82f6;
            margin-bottom: 2rem;
        }
        
        .logo {
            font-size: 1.5rem;
            font-weight: bold;
            color: #3b82f6;
        }
        
        .date {
            color: #666;
            font-size: 0.9rem;
        }
        
        .main-title {
            color: #1e40af;
            font-size: 1.8rem;
            margin-bottom: 1.5rem;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid #e5e7eb;
        }
        
        h1 { color: #1e40af; font-size: 1.5rem; margin-top: 2rem; }
        h2 { color: #3b82f6; font-size: 1.3rem; margin-top: 1.5rem; border-left: 4px solid #3b82f6; padding-left: 0.5rem; }
        h3 { color: #6366f1; font-size: 1.1rem; margin-top: 1rem; }
        
        p { margin: 0.8rem 0; text-align: justify; }
        
        ul, ol { margin: 1rem 0; padding-left: 2rem; }
        li { margin: 0.3rem 0; }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 1rem 0;
            font-size: 0.9rem;
        }
        
        th, td {
            border: 1px solid #d1d5db;
            padding: 0.5rem;
            text-align: left;
        }
        
        th {
            background: #f3f4f6;
            font-weight: 600;
        }
        
        tr:nth-child(even) {
            background: #f9fafb;
        }
        
        code {
            background: #f3f4f6;
            padding: 0.2rem 0.4rem;
            border-radius: 3px;
            font-size: 0.85rem;
        }
        
        pre {
            background: #1f2937;
            color: #f9fafb;
            padding: 1rem;
            border-radius: 5px;
            overflow-x: auto;
        }
        
        blockquote {
            border-left: 4px solid #3b82f6;
            margin: 1rem 0;
            padding: 0.5rem 1rem;
            background: #eff6ff;
            font-style: italic;
        }
        
        footer {
            margin-top: 3rem;
            padding-top: 1rem;
            border-top: 1px solid #e5e7eb;
            text-align: center;
            color: #666;
            font-size: 0.8rem;
        }
        
        .emoji {
            font-size: 1.2em;
        }
        """


# Singleton
report_generator = ReportGenerator()
