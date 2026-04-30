import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Card, CardContent, CardHeader } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { ScrollArea } from './ui/scroll-area';
import {
  X, Send, Sparkles, Phone, MessageSquare,
  Lightbulb, Building2, Layers, Headphones, Mail, MapPin, CalendarCheck
} from 'lucide-react';
import { toast } from 'sonner';
import { useLocation } from 'react-router-dom';
import api from '../lib/api';
import { trackAuraInteraction, trackWhatsAppClick, trackCallClick, trackCTAClick } from '../utils/trackEvent';

const API = process.env.REACT_APP_BACKEND_URL;
const WHATSAPP_NUMBER = '971501234567';
const PHONE_NUMBER = '+971-50-1234567';
const SALES_EMAIL = 'sales@lumibright.co.uk';

const CTA_CONFIG = {
  whatsapp: {
    label: 'WhatsApp',
    icon: MessageSquare,
    color: 'bg-[#25D366] hover:bg-[#1fb855] text-white',
    action: (ctx) => { trackWhatsAppClick({ source: 'aura' }); window.open(`https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(ctx || 'Hi, I am enquiring about Lumibright lighting products.')}`, '_blank'); },
  },
  call: {
    label: 'Call Us',
    icon: Phone,
    color: 'bg-[#1A1A1A] hover:bg-[#333] text-white',
    action: () => { trackCallClick({ source: 'aura' }); window.open(`tel:${PHONE_NUMBER}`); },
  },
  email: {
    label: 'Email',
    icon: Mail,
    color: 'bg-[#0066CC] hover:bg-[#0052a3] text-white',
    action: (ctx) => { trackCTAClick('email', { source: 'aura' }); window.open(`mailto:${SALES_EMAIL}?subject=Lighting Enquiry&body=${encodeURIComponent(ctx || 'Hi, I would like to discuss a lighting project.')}`); },
  },
  visit: {
    label: 'Visit Showroom',
    icon: MapPin,
    color: 'bg-[#8B5CF6] hover:bg-[#7c3aed] text-white',
    action: () => { trackCTAClick('visit_showroom'); window.open(`${API}/contact`, '_blank'); },
  },
  book_consultation: {
    label: 'Book Consultation',
    icon: CalendarCheck,
    color: 'bg-[#C4A265] hover:bg-[#b5934f] text-white',
    action: () => { trackCTAClick('book_consultation'); window.open(`https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent('Hi, I would like to book a lighting consultation with Lumibright.')}`, '_blank'); },
  },
};

export const AuraChatFinal = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [isTyping, setIsTyping] = useState(false);
  const [leadCaptured, setLeadCaptured] = useState(false);
  const messagesEndRef = useRef(null);
  const location = useLocation();

  // Build page context from current URL
  const pageContext = location.pathname.split('/').filter(Boolean).join(' > ') || 'homepage';

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    if (messages.length === 0) {
      setMessages([{
        type: 'aura',
        content: "Good day. I am AURA, Lumibright's lighting consultant. What kind of project are you working on? I can help you find the right solution.",
        timestamp: new Date().toISOString(),
        ctas: [],
      }]);
    }
  }, []);

  const sendMessage = useCallback(async (quickMessage = null) => {
    const textToSend = quickMessage || inputMessage;
    if (!textToSend.trim()) return;

    setMessages(prev => [...prev, {
      type: 'user',
      content: textToSend,
      timestamp: new Date().toISOString(),
    }]);
    setInputMessage('');
    setIsTyping(true);

    try {
      trackAuraInteraction({ message_count: messages.length, page: pageContext });
      const response = await api.post('/aura/chat', {
        message: textToSend,
        session_id: sessionId,
        page_context: pageContext,
      });

      if (!sessionId) setSessionId(response.session_id);
      if (response.lead_captured) setLeadCaptured(true);

      setMessages(prev => [...prev, {
        type: 'aura',
        content: response.response,
        timestamp: new Date().toISOString(),
        ctas: response.ctas || [],
        stage: response.conversation_stage,
        userType: response.user_type,
      }]);

      // If email detected, show confirmation
      if (response.detected_email) {
        toast.success('Contact details received — our team will follow up.');
      }

    } catch (error) {
      console.error('Chat error:', error);
      setMessages(prev => [...prev, {
        type: 'aura',
        content: 'I apologize for the interruption. Please reach out to our team directly at sales@lumibright.co.uk or WhatsApp us for immediate assistance.',
        timestamp: new Date().toISOString(),
        ctas: ['whatsapp', 'email'],
      }]);
    } finally {
      setIsTyping(false);
    }
  }, [inputMessage, sessionId]);

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const quickActions = [
    { icon: Building2, text: 'My Project', query: 'I have a lighting project I need help with' },
    { icon: Lightbulb, text: 'Product Advice', query: 'I need help choosing the right lighting products' },
    { icon: Layers, text: 'System Design', query: 'I need a lighting system design for my space' },
    { icon: Headphones, text: 'Talk to Expert', query: 'I would like to speak with a lighting specialist' },
  ];

  // ─── CLOSED STATE: Floating button ───
  if (!isOpen) {
    return (
      <div
        className="fixed bottom-[70px] right-5 xl:bottom-6 z-50 cursor-pointer group"
        onClick={() => setIsOpen(true)}
        data-testid="aura-chat-button"
      >
        <div className="relative">
          <div className="absolute inset-0 rounded-full bg-[#C4A265]/20 blur-xl animate-pulse" />
          <div className="relative w-16 h-16 rounded-full bg-[#1A1A1A] flex items-center justify-center shadow-[0_8px_32px_rgba(0,0,0,0.3)] hover:scale-105 transition-transform duration-200 border border-[#C4A265]/30">
            <img
              src="/aura-avatar.png"
              alt="AURA"
              className="w-14 h-14 rounded-full object-cover"
              onError={(e) => { e.target.style.display = 'none'; e.target.nextSibling.style.display = 'flex'; }}
            />
            <div className="w-14 h-14 rounded-full bg-gradient-to-br from-[#C4A265] to-[#1A1A1A] items-center justify-center hidden">
              <Sparkles className="w-6 h-6 text-white" />
            </div>
          </div>
          <div className="absolute -top-1 -right-1 w-4 h-4 bg-[#25D366] rounded-full border-2 border-white" />
          <div className="absolute bottom-0 left-1/2 -translate-x-1/2 translate-y-[calc(100%+8px)] bg-[#1A1A1A] text-white rounded-md px-3 py-1.5 opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap text-xs font-medium shadow-lg">
            Ask AURA
          </div>
        </div>
      </div>
    );
  }

  // ─── OPEN STATE: Chat panel ───
  return (
    <Card
      className="fixed bottom-[70px] right-4 xl:bottom-6 xl:right-6 w-[calc(100vw-2rem)] sm:w-[400px] h-[calc(100vh-10rem)] sm:h-[620px] flex flex-col z-50 shadow-[0_16px_64px_rgba(0,0,0,0.25)] border border-[#E0E0E0] animate-in slide-in-from-bottom-4 duration-200 rounded-2xl overflow-hidden bg-white"
      data-testid="aura-chat-widget"
    >
      {/* ─── HEADER ─── */}
      <CardHeader className="bg-[#1A1A1A] px-4 py-3 space-y-0">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="relative w-10 h-10 rounded-full overflow-hidden bg-[#C4A265]/20 flex-shrink-0">
              <img src="/aura-avatar.png" alt="AURA" className="w-full h-full object-cover" onError={(e) => { e.target.style.display='none'; }} />
              <div className="absolute inset-0 flex items-center justify-center">
                <Sparkles className="w-5 h-5 text-[#C4A265]" />
              </div>
            </div>
            <div>
              <div className="text-white font-semibold text-sm tracking-wide">AURA</div>
              <div className="text-[#999] text-[10px] tracking-wider uppercase">Lighting Consultant</div>
            </div>
          </div>
          <div className="flex items-center gap-1">
            {/* Sticky WhatsApp Button */}
            <Button
              variant="ghost"
              size="icon"
              data-testid="aura-header-whatsapp"
              className="h-8 w-8 text-[#25D366] hover:bg-[#25D366]/10 rounded-full"
              onClick={() => CTA_CONFIG.whatsapp.action()}
              title="WhatsApp us"
            >
              <MessageSquare className="w-4 h-4" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              className="h-8 w-8 text-[#666] hover:bg-white/10 rounded-full"
              onClick={() => setIsOpen(false)}
              title="Close"
            >
              <X className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </CardHeader>

      <CardContent className="flex-1 p-0 overflow-hidden flex flex-col bg-[#FAFAFA]">
        {/* ─── MESSAGES ─── */}
        <ScrollArea className="flex-1 p-4">
          <div className="space-y-4">
            {messages.map((msg, idx) => (
              <div key={idx} className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'} animate-in fade-in-50 slide-in-from-bottom-1 duration-200`}>
                {msg.type === 'aura' && (
                  <div className="w-7 h-7 rounded-full mr-2 flex-shrink-0 bg-[#1A1A1A] flex items-center justify-center overflow-hidden">
                    <img src="/aura-avatar.png" alt="" className="w-full h-full object-cover" onError={(e) => { e.target.style.display='none'; }} />
                    <Sparkles className="w-3.5 h-3.5 text-[#C4A265] absolute" />
                  </div>
                )}
                <div className="flex flex-col gap-1.5 max-w-[80%]">
                  <div
                    className={`rounded-2xl px-3.5 py-2.5 text-[13px] leading-relaxed ${
                      msg.type === 'user'
                        ? 'bg-[#1A1A1A] text-white rounded-br-md'
                        : 'bg-white text-[#1A1A1A] border border-[#E8E8E8] rounded-bl-md shadow-sm'
                    }`}
                    style={{ wordBreak: 'break-word' }}
                  >
                    <p className="whitespace-pre-wrap">{msg.content?.replace(/\*\*/g, '').replace(/\*/g, '')}</p>
                  </div>

                  {/* Inline CTA buttons */}
                  {msg.type === 'aura' && msg.ctas && msg.ctas.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 mt-0.5" data-testid="aura-cta-buttons">
                      {msg.ctas.map(ctaKey => {
                        const cta = CTA_CONFIG[ctaKey];
                        if (!cta) return null;
                        const Icon = cta.icon;
                        return (
                          <button
                            key={ctaKey}
                            data-testid={`aura-cta-${ctaKey}`}
                            onClick={() => cta.action(msg.content)}
                            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[11px] font-semibold tracking-wide transition-all duration-150 ${cta.color}`}
                          >
                            <Icon className="w-3 h-3" />
                            {cta.label}
                          </button>
                        );
                      })}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {isTyping && (
              <div className="flex justify-start animate-in fade-in-50">
                <div className="w-7 h-7 rounded-full mr-2 bg-[#1A1A1A] flex items-center justify-center flex-shrink-0">
                  <Sparkles className="w-3.5 h-3.5 text-[#C4A265]" />
                </div>
                <div className="bg-white border border-[#E8E8E8] rounded-2xl rounded-bl-md px-4 py-3 shadow-sm">
                  <div className="flex gap-1">
                    <div className="w-1.5 h-1.5 bg-[#C4A265] rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                    <div className="w-1.5 h-1.5 bg-[#C4A265] rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                    <div className="w-1.5 h-1.5 bg-[#C4A265] rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        </ScrollArea>

        {/* ─── QUICK ACTIONS (only on first message) ─── */}
        {messages.length === 1 && (
          <div className="px-4 pb-2">
            <div className="grid grid-cols-2 gap-2">
              {quickActions.map((action, idx) => {
                const Icon = action.icon;
                return (
                  <button
                    key={idx}
                    data-testid={`aura-quick-${idx}`}
                    className="flex items-center gap-2 px-3 py-2.5 rounded-xl border border-[#E8E8E8] bg-white hover:border-[#C4A265] hover:bg-[#C4A265]/5 transition-colors text-left"
                    onClick={() => sendMessage(action.query)}
                  >
                    <Icon className="w-4 h-4 text-[#C4A265] flex-shrink-0" />
                    <span className="text-[11px] font-medium text-[#1A1A1A]">{action.text}</span>
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {/* ─── INPUT ─── */}
        <div className="p-3 border-t border-[#E8E8E8] bg-white">
          <div className="flex gap-2">
            <Input
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask about lighting solutions..."
              className="flex-1 h-10 text-sm border-[#E0E0E0] focus:border-[#C4A265] rounded-xl bg-[#FAFAFA]"
              disabled={isTyping}
              data-testid="aura-message-input"
            />
            <Button
              onClick={() => sendMessage()}
              disabled={!inputMessage.trim() || isTyping}
              size="icon"
              className="h-10 w-10 rounded-xl bg-[#1A1A1A] hover:bg-[#333] text-white"
              data-testid="aura-send-button"
            >
              <Send className="w-4 h-4" />
            </Button>
          </div>
          <div className="text-[9px] text-[#999] text-center mt-1.5 tracking-wider uppercase">
            Powered by AURA AI — Lumibright Lighting
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default AuraChatFinal;
