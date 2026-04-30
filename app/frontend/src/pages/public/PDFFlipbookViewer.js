import React from 'react';
import { Worker, Viewer, SpecialZoomLevel } from '@react-pdf-viewer/core';
import { defaultLayoutPlugin } from '@react-pdf-viewer/default-layout';
import { ScrollMode, ViewMode } from '@react-pdf-viewer/core';
import '@react-pdf-viewer/core/lib/styles/index.css';
import '@react-pdf-viewer/default-layout/lib/styles/index.css';
import { Share2, X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useParams, useNavigate } from 'react-router-dom';
import { cataloguesData } from '@/data/cataloguesData';

const PDFFlipbookViewer = () => {
  const { type, id } = useParams();
  const navigate = useNavigate();

  const brochureData = cataloguesData[type]?.find(item => item.id === parseInt(id));

  const defaultLayoutPluginInstance = defaultLayoutPlugin({
    sidebarTabs: (defaultTabs) => [defaultTabs[0]],
    renderToolbar: (Toolbar) => (
      <Toolbar>
        {(slots) => {
          const {
            CurrentPageInput, Download, EnterFullScreen, GoToNextPage, GoToPreviousPage,
            NumberOfPages, Print, ShowSearchPopover, SwitchViewMode, Zoom, ZoomIn, ZoomOut,
            ...rest
          } = slots;
          return (
            <div className="rpv-toolbar" role="toolbar" style={{ display: 'flex', alignItems: 'center', width: '100%' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '2px' }}>
                <ShowSearchPopover />
                <GoToPreviousPage />
                <CurrentPageInput /> / <NumberOfPages />
                <GoToNextPage />
              </div>
              <div style={{ flex: 1 }} />
              <div style={{ display: 'flex', alignItems: 'center', gap: '2px' }}>
                <ZoomOut />
                <Zoom />
                <ZoomIn />
              </div>
              <div style={{ flex: 1 }} />
              <div style={{ display: 'flex', alignItems: 'center', gap: '2px' }}>
                <SwitchViewMode />
                <EnterFullScreen />
              </div>
            </div>
          );
        }}
      </Toolbar>
    ),
  });

  const handleWhatsAppShare = () => {
    const text = `Check out this catalogue: ${brochureData?.title}`;
    const url = window.location.href;
    window.open(`https://wa.me/?text=${encodeURIComponent(text + ' ' + url)}`, '_blank');
  };

  if (!brochureData) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-900" data-testid="viewer-not-found">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-white mb-4">Brochure not found</h1>
          <Button onClick={() => navigate('/catalogues')} variant="outline">
            Back to Catalogues
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col bg-slate-900" data-testid="pdf-viewer-page">
      {/* Header */}
      <div className="bg-slate-800 border-b border-slate-700 p-4 flex items-center justify-between relative z-50">
        <div className="flex items-center gap-3">
          <Button
            variant="ghost"
            size="icon"
            onClick={() => navigate('/catalogues')}
            className="text-white hover:bg-slate-700"
            data-testid="close-viewer-btn"
          >
            <X className="w-5 h-5" />
          </Button>
          <div>
            <h1 className="text-white font-semibold text-sm line-clamp-1" data-testid="viewer-title">
              {brochureData.title}
            </h1>
            <p className="text-slate-400 text-xs uppercase">{type}</p>
          </div>
        </div>
        <Button
          onClick={handleWhatsAppShare}
          className="bg-green-600 hover:bg-green-700 text-white"
          size="sm"
          data-testid="whatsapp-share-btn"
        >
          <Share2 className="w-4 h-4 mr-2" />
          Share on WhatsApp
        </Button>
      </div>

      {/* PDF Viewer */}
      <div className="flex-1 overflow-hidden" data-testid="pdf-viewer-container">
        <Worker workerUrl="https://unpkg.com/pdfjs-dist@3.11.174/build/pdf.worker.min.js">
          <Viewer
            fileUrl={brochureData.pdfUrl}
            plugins={[defaultLayoutPluginInstance]}
            defaultScale={SpecialZoomLevel.PageFit}
            scrollMode={ScrollMode.Vertical}
            viewMode={ViewMode.DualPage}
            initialPage={0}
          />
        </Worker>
      </div>

      {/* CSS overrides for viewer - hide download/print/open, clean toolbar */}
      <style>{`
        .rpv-toolbar { padding: 4px 8px; }
        /* Hide download button */
        [data-testid="get-file__download-button"] {
          display: none !important;
        }
        /* Hide print button */
        [data-testid="print__button"] {
          display: none !important;
        }
        /* Hide open file button */
        [data-testid="open__button"] {
          display: none !important;
        }
      `}</style>
    </div>
  );
};

export default PDFFlipbookViewer;
