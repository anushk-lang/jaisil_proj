import React, { useState, useEffect } from 'react';
import { Document, Page, pdfjs } from 'react-pdf';

pdfjs.GlobalWorkerOptions.workerSrc = `https://unpkg.com/pdfjs-dist@${pdfjs.version}/build/pdf.worker.min.mjs`;

const PDFThumbnail = ({ pdfUrl, title }) => {
  const [thumbnail, setThumbnail] = useState(null);
  const [error, setError] = useState(false);

  const onDocumentLoadSuccess = () => {
    // Document loaded, page will render
  };

  const onRenderSuccess = (page) => {
    // Get the canvas element
    const canvas = document.querySelector(`canvas[data-page-number="1"]`);
    if (canvas) {
      try {
        const dataUrl = canvas.toDataURL('image/jpeg', 0.6);
        setThumbnail(dataUrl);
      } catch (err) {
        console.error('Failed to generate thumbnail:', err);
        setError(true);
      }
    }
  };

  const onLoadError = (error) => {
    console.error('PDF load error:', error);
    setError(true);
  };

  if (error) {
    return (
      <div className="w-full h-full flex items-center justify-center bg-slate-100">
        <span className="text-6xl">📄</span>
      </div>
    );
  }

  if (thumbnail) {
    return (
      <img
        src={thumbnail}
        alt={title}
        className="w-full h-full object-cover"
      />
    );
  }

  return (
    <div className="w-full h-full relative">
      <div className="absolute inset-0 flex items-center justify-center bg-slate-100">
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-slate-400 mx-auto mb-2"></div>
          <p className="text-xs text-slate-500">Loading...</p>
        </div>
      </div>
      <div className="absolute opacity-0 pointer-events-none">
        <Document
          file={pdfUrl}
          onLoadSuccess={onDocumentLoadSuccess}
          onLoadError={onLoadError}
          loading=""
        >
          <Page
            pageNumber={1}
            width={300}
            renderTextLayer={false}
            renderAnnotationLayer={false}
            onRenderSuccess={onRenderSuccess}
          />
        </Document>
      </div>
    </div>
  );
};

export default PDFThumbnail;
