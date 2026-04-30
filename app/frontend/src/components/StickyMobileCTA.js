import React, { useState } from 'react';
import { Phone, MessageCircle, Mail, X } from 'lucide-react';
import { trackWhatsAppClick, trackCallClick, trackEnquirySubmit } from '../utils/trackEvent';

const WHATSAPP_NUMBER = '447000000000';
const PHONE_NUMBER = '+442012345678';

function EnquiryMiniForm({ onClose, pageContext }) {
  const [step, setStep] = useState(1);
  const [form, setForm] = useState({ name: '', email: '', message: '' });
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    trackEnquirySubmit({ page: pageContext, ...form });
    try {
      const API = process.env.REACT_APP_BACKEND_URL;
      await fetch(`${API}/api/brochure-requests`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          brochure_id: 0,
          brochure_title: `Enquiry from ${pageContext}`,
          name: form.name,
          email: form.email,
          company: '',
          phone: '',
          message: form.message,
        }),
      });
    } catch (e) { /* silent */ }
    setSubmitted(true);
    setTimeout(onClose, 2000);
  };

  if (submitted) {
    return (
      <div className="fixed inset-0 z-[60] flex items-end justify-center sm:items-center bg-black/50 backdrop-blur-sm" onClick={onClose}>
        <div className="bg-[#1A1A1A] rounded-t-2xl sm:rounded-2xl w-full max-w-md p-8 text-center" onClick={e => e.stopPropagation()}>
          <div className="text-xl text-white mb-2" style={{ fontFamily: 'Satoshi, sans-serif', fontWeight: 300 }}>Thank you</div>
          <p className="text-neutral-400 text-sm">Our team will be in touch shortly.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="fixed inset-0 z-[60] flex items-end justify-center sm:items-center bg-black/50 backdrop-blur-sm" onClick={onClose}>
      <div
        className="bg-[#1A1A1A] rounded-t-2xl sm:rounded-2xl w-full max-w-md p-6 pb-8"
        style={{ paddingBottom: 'calc(1.5rem + env(safe-area-inset-bottom, 0px))' }}
        onClick={e => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-5">
          <h3 className="text-base text-white" style={{ fontFamily: 'Satoshi, sans-serif' }}>
            <span style={{ fontWeight: 300 }}>QUICK</span>{' '}
            <span style={{ fontWeight: 700 }}>ENQUIRY</span>
          </h3>
          <button onClick={onClose} className="p-1 rounded-full hover:bg-white/10 text-neutral-400 hover:text-white transition-colors" data-testid="enquiry-close-btn">
            <X className="w-5 h-5" />
          </button>
        </div>
        <form onSubmit={handleSubmit} className="space-y-3">
          {step === 1 && (
            <>
              <textarea
                placeholder="What are you looking for?"
                value={form.message}
                onChange={e => setForm(f => ({ ...f, message: e.target.value }))}
                className="w-full bg-white/10 border border-white/15 rounded-lg p-3.5 text-sm text-white placeholder-neutral-500 resize-none h-28 focus:outline-none focus:ring-1 focus:ring-[#C4A265]"
                required
                data-testid="enquiry-message-input"
              />
              <button
                type="button"
                onClick={() => setStep(2)}
                className="w-full bg-[#C4A265] text-[#1A1A1A] py-3 rounded-lg text-sm tracking-wide uppercase transition-colors hover:bg-[#d4b275]"
                style={{ fontFamily: 'Satoshi, sans-serif', fontWeight: 700 }}
                disabled={!form.message.trim()}
                data-testid="enquiry-next-btn"
              >
                Next
              </button>
            </>
          )}
          {step === 2 && (
            <>
              <input
                type="text"
                placeholder="Your name"
                value={form.name}
                onChange={e => setForm(f => ({ ...f, name: e.target.value }))}
                className="w-full bg-white/10 border border-white/15 rounded-lg p-3.5 text-sm text-white placeholder-neutral-500 focus:outline-none focus:ring-1 focus:ring-[#C4A265]"
                required
                data-testid="enquiry-name-input"
              />
              <input
                type="email"
                placeholder="Email address"
                value={form.email}
                onChange={e => setForm(f => ({ ...f, email: e.target.value }))}
                className="w-full bg-white/10 border border-white/15 rounded-lg p-3.5 text-sm text-white placeholder-neutral-500 focus:outline-none focus:ring-1 focus:ring-[#C4A265]"
                required
                data-testid="enquiry-email-input"
              />
              <button
                type="submit"
                className="w-full bg-[#C4A265] text-[#1A1A1A] py-3 rounded-lg text-sm tracking-wide uppercase transition-colors hover:bg-[#d4b275]"
                style={{ fontFamily: 'Satoshi, sans-serif', fontWeight: 700 }}
                data-testid="enquiry-submit-btn"
              >
                Send Enquiry
              </button>
            </>
          )}
        </form>
      </div>
    </div>
  );
}

export default function StickyMobileCTA({ pageContext = '' }) {
  const [showEnquiry, setShowEnquiry] = useState(false);

  const whatsappUrl = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(`Hi, I'm interested in Lumibright products. [${pageContext}]`)}`;

  return (
    <>
      {showEnquiry && (
        <EnquiryMiniForm
          onClose={() => setShowEnquiry(false)}
          pageContext={pageContext}
        />
      )}
      {/* Dark premium CTA bar — visible on mobile + tablet, hidden on desktop */}
      <div
        className="fixed bottom-0 left-0 right-0 z-50 xl:hidden"
        style={{ paddingBottom: 'env(safe-area-inset-bottom, 0px)' }}
        data-testid="sticky-mobile-cta"
      >
        <div className="bg-[#1A1A1A] border-t border-[#333]">
          <div className="flex items-center h-14 max-w-lg mx-auto">
            {/* WhatsApp */}
            <a
              href={whatsappUrl}
              target="_blank"
              rel="noopener noreferrer"
              onClick={() => trackWhatsAppClick({ page: pageContext })}
              className="flex-1 flex items-center justify-center gap-2 h-full text-[#25D366] hover:bg-white/5 transition-colors"
              data-testid="cta-whatsapp-btn"
            >
              <MessageCircle className="w-[18px] h-[18px]" />
              <span className="text-[11px] tracking-wide uppercase" style={{ fontFamily: 'Satoshi, sans-serif', fontWeight: 500 }}>WhatsApp</span>
            </a>

            <div className="w-px h-6 bg-[#333]" />

            {/* Call */}
            <a
              href={`tel:${PHONE_NUMBER}`}
              onClick={() => trackCallClick({ page: pageContext })}
              className="flex-1 flex items-center justify-center gap-2 h-full text-white hover:bg-white/5 transition-colors"
              data-testid="cta-call-btn"
            >
              <Phone className="w-[18px] h-[18px]" />
              <span className="text-[11px] tracking-wide uppercase" style={{ fontFamily: 'Satoshi, sans-serif', fontWeight: 500 }}>Call Us</span>
            </a>

            <div className="w-px h-6 bg-[#333]" />

            {/* Enquiry */}
            <button
              onClick={() => setShowEnquiry(true)}
              className="flex-1 flex items-center justify-center gap-2 h-full text-[#C4A265] hover:bg-white/5 transition-colors"
              data-testid="cta-enquiry-btn"
            >
              <Mail className="w-[18px] h-[18px]" />
              <span className="text-[11px] tracking-wide uppercase" style={{ fontFamily: 'Satoshi, sans-serif', fontWeight: 500 }}>Enquiry</span>
            </button>
          </div>
        </div>
      </div>
    </>
  );
}
