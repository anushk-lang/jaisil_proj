import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { Document, Page, pdfjs } from 'react-pdf';
import { ChevronLeft, ChevronRight, Download, ZoomIn, ZoomOut, Maximize2, X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';

// Set worker path for PDF.js
pdfjs.GlobalWorkerOptions.workerSrc = `//unpkg.com/pdfjs-dist@${pdfjs.version}/build/pdf.worker.min.mjs`;

const PDFViewerPage = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const pdfUrl = searchParams.get('url');
  
  const [numPages, setNumPages] = useState(null);
  const [pageNumber, setPageNumber] = useState(1);
  const [scale, setScale] = useState(1.0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isFullscreen, setIsFullscreen] = useState(false);

  useEffect(() => {
    if (!pdfUrl) {
      setError('No PDF URL provided');
    }
  }, [pdfUrl]);

  const onDocumentLoadSuccess = ({ numPages }) => {
    setNumPages(numPages);
    setIsLoading(false);
    setError(null);
  };

  const onDocumentLoadError = (error) => {
    console.error('PDF loading error:', error);
    setError('Failed to load PDF. Please try again.');
    setIsLoading(false);
  };

  const changePage = (offset) => {
    setPageNumber(prevPageNumber => Math.min(Math.max(1, prevPageNumber + offset), numPages));
  };

  const handleZoomIn = () => {
    setScale(prev => Math.min(prev + 0.2, 3.0));
  };

  const handleZoomOut = () => {
    setScale(prev => Math.max(prev - 0.2, 0.5));
  };

  const toggleFullscreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen();
      setIsFullscreen(true);
    } else {
      document.exitFullscreen();
      setIsFullscreen(false);
    }
  };

  const handleDownload = () => {
    const link = document.createElement('a');
    link.href = pdfUrl;
    link.download = pdfUrl.split('/').pop() || 'catalogue.pdf';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  if (!pdfUrl) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="text-center">
          <h2 className="text-2xl font-semibold mb-2">No PDF Selected</h2>
          <p className="text-muted-foreground mb-4">Please select a catalogue to view</p>
          <Button onClick={() => navigate('/catalogues')}>
            Back to Catalogues
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header with Controls */}
      <div className="sticky top-0 z-50 bg-background border-b shadow-sm">
        <div className="max-w-screen-2xl mx-auto px-4 py-3">
          <div className="flex items-center justify-between">
            {/* Left: Back Button */}
            <Button
              variant="ghost"
              onClick={() => navigate('/catalogues')}
              className="gap-2"
            >
              <X className="w-4 h-4" />
              Close
            </Button>

            {/* Center: Page Info */}
            <div className="flex items-center gap-4">
              <Button
                variant="outline"
                size="icon"
                onClick={() => changePage(-1)}
                disabled={pageNumber <= 1 || isLoading}
              >
                <ChevronLeft className="w-4 h-4" />
              </Button>
              
              <Badge variant="secondary" className="px-4 py-1 text-sm">
                {isLoading ? 'Loading...' : `Page ${pageNumber} of ${numPages}`}
              </Badge>
              
              <Button
                variant="outline"
                size="icon"
                onClick={() => changePage(1)}
                disabled={pageNumber >= numPages || isLoading}
              >
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>

            {/* Right: Zoom & Actions */}
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                size="icon"
                onClick={handleZoomOut}
                disabled={scale <= 0.5}
              >
                <ZoomOut className="w-4 h-4" />
              </Button>
              
              <Badge variant="outline" className="px-3">
                {Math.round(scale * 100)}%
              </Badge>
              
              <Button
                variant="outline"
                size="icon"
                onClick={handleZoomIn}
                disabled={scale >= 3.0}
              >
                <ZoomIn className="w-4 h-4" />
              </Button>
              
              <div className="w-px h-6 bg-border mx-2" />
              
              <Button
                variant="outline"
                size="icon"
                onClick={toggleFullscreen}
                title="Fullscreen"
              >
                <Maximize2 className="w-4 h-4" />
              </Button>
              
              <Button
                onClick={handleDownload}
                className="gap-2"
              >
                <Download className="w-4 h-4" />
                Download
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* PDF Content */}
      <div className="flex justify-center py-8">
        <div className="bg-white shadow-2xl">
          {error ? (
            <div className="p-12 text-center">
              <p className="text-destructive mb-4">{error}</p>
              <Button onClick={() => navigate('/catalogues')}>
                Back to Catalogues
              </Button>
            </div>
          ) : (
            <Document
              file={pdfUrl}
              onLoadSuccess={onDocumentLoadSuccess}
              onLoadError={onDocumentLoadError}
              loading={
                <div className="flex items-center justify-center p-12">
                  <div className="text-center">
                    <div className="inline-block w-12 h-12 border-4 border-[hsl(var(--accent))] border-t-transparent rounded-full animate-spin mb-4" />
                    <p className="text-muted-foreground">Loading PDF...</p>
                  </div>
                </div>
              }
            >
              <Page
                pageNumber={pageNumber}
                scale={scale}
                renderTextLayer={true}
                renderAnnotationLayer={true}
                loading=""
              />
            </Document>
          )}
        </div>
      </div>

      {/* Keyboard Shortcuts Info */}
      {!isFullscreen && (
        <div className="fixed bottom-4 right-4 bg-background/95 backdrop-blur-sm border rounded-lg p-3 text-xs text-muted-foreground shadow-lg">
          <div className="font-semibold mb-1">Keyboard Shortcuts</div>
          <div>← → : Navigate pages</div>
          <div>+ - : Zoom in/out</div>
        </div>
      )}
    </div>
  );
};

export default PDFViewerPage;
