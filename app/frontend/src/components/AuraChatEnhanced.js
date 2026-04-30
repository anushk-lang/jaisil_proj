import React, { useState, useEffect, useRef } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from './ui/dialog';
import { 
  MessageCircle, X, Send, Sparkles, Mail, Mic, MicOff, 
  Volume2, VolumeX, Minimize2, Maximize2, Zap, Home,
  ShoppingBag, Package, Phone
} from 'lucide-react';
import { toast } from 'sonner';
import api from '../lib/api';

export const AuraChat = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [isMinimized, setIsMinimized] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [isTyping, setIsTyping] = useState(false);
  const [showLeadForm, setShowLeadForm] = useState(false);
  const [leadData, setLeadData] = useState({ email: '', name: '', company: '' });
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(false);
  const [quickReplies, setQuickReplies] = useState([]);
  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);
  const synthRef = useRef(null);

  // Initialize speech recognition and synthesis
  useEffect(() => {
    // Check for Web Speech API support
    if ('SpeechRecognition' in window || 'webkitSpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = false;
      recognitionRef.current.lang = 'en-GB'; // British English
      
      recognitionRef.current.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setInputMessage(transcript);
        setIsListening(false);
      };
      
      recognitionRef.current.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsListening(false);
        toast.error('Voice recognition failed. Please try again.');
      };
      
      recognitionRef.current.onend = () => {
        setIsListening(false);
      };
    }
    
    // Initialize speech synthesis
    if ('speechSynthesis' in window) {
      synthRef.current = window.speechSynthesis;
      
      // Load voices - they might not be available immediately
      const loadVoices = () => {
        const voices = synthRef.current.getVoices();
        console.log('Available voices:', voices.length);
      };
      
      // Chrome loads voices asynchronously
      if (synthRef.current.onvoiceschanged !== undefined) {
        synthRef.current.onvoiceschanged = loadVoices;
      }
      
      // Also try loading immediately
      loadVoices();
    } else {
      console.warn('Speech synthesis not supported');
    }
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Initialize with greeting
    if (messages.length === 0) {
      setMessages([{
        type: 'aura',
        content: "Good day! I'm AURA, Lumibright's lighting consultant. How may I illuminate your project today? ✨",
        timestamp: new Date().toISOString()
      }]);
      
      // Set initial quick replies
      setQuickReplies([
        { icon: ShoppingBag, text: "I need retail lighting", query: "I need lighting for a retail store" },
        { icon: Home, text: "Residential project", query: "I'm looking for residential lighting solutions" },
        { icon: Package, text: "View product catalog", query: "Show me your product catalog" },
        { icon: Phone, text: "Speak to consultant", query: "I'd like to speak with a lighting consultant" }
      ]);
    }
  }, []);

  const toggleVoiceListening = () => {
    if (!recognitionRef.current) {
      toast.error('Voice recognition not supported in your browser');
      return;
    }
    
    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    } else {
      try {
        recognitionRef.current.start();
        setIsListening(true);
      } catch (error) {
        toast.error('Could not start voice recognition');
      }
    }
  };

  const speakMessage = (text) => {
    if (!synthRef.current || !voiceEnabled || !text) return;
    
    synthRef.current.cancel();
    
    // Clean text
    const cleanText = text
      .replace(/[^\w\s.,!?'-]/g, ' ')
      .replace(/\*\*/g, '')
      .replace(/\*/g, '')
      .replace(/\s+/g, ' ')
      .trim();
    
    if (!cleanText) return;
    
    const speak = () => {
      const voices = synthRef.current.getVoices();
      
      // If no voices yet, wait and retry
      if (voices.length === 0) {
        setTimeout(speak, 100);
        return;
      }
      
      const utterance = new SpeechSynthesisUtterance(cleanText);
      utterance.lang = 'en-GB';
      utterance.rate = 0.9;
      utterance.pitch = 1.1;
      utterance.volume = 1.0;
      
      // Select voice
      const voice = voices.find(v => v.lang.includes('en-GB')) || 
                    voices.find(v => v.lang.startsWith('en-')) || 
                    voices[0];
      
      if (voice) utterance.voice = voice;
      
      utterance.onstart = () => setIsSpeaking(true);
      utterance.onend = () => setIsSpeaking(false);
      utterance.onerror = () => setIsSpeaking(false);
      
      synthRef.current.speak(utterance);
    };
    
    speak();
  };

  const sendMessage = async (messageText = null) => {
    const textToSend = messageText || inputMessage;
    if (!textToSend.trim()) return;

    const userMessage = {
      type: 'user',
      content: textToSend,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsTyping(true);
    setQuickReplies([]); // Clear quick replies when user sends message

    try {
      const response = await api.post('/aura/chat', {
        message: textToSend,
        session_id: sessionId
      });

      // Save session ID
      if (!sessionId) {
        setSessionId(response.session_id);
      }

      const auraMessage = {
        type: 'aura',
        content: response.response,
        timestamp: new Date().toISOString(),
        is_requesting_lead: response.is_requesting_lead
      };

      setMessages(prev => [...prev, auraMessage]);
      
      // Speak AURA's response if voice is enabled
      speakMessage(response.response);

      // Generate contextual quick replies based on conversation
      generateQuickReplies(textToSend, response.response);

      // If AURA is requesting lead info
      if (response.is_requesting_lead && !leadData.email) {
        setTimeout(() => {
          setShowLeadForm(true);
        }, 1500);
      }

    } catch (error) {
      console.error('Chat error:', error);
      toast.error('Failed to send message. Please try again.');
      const errorMessage = {
        type: 'aura',
        content: "I apologize, but I'm experiencing a brief technical issue. Please try again in a moment. 🌟",
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  const generateQuickReplies = (userMessage, auraResponse) => {
    const lowerUser = userMessage.toLowerCase();
    const lowerAura = auraResponse.toLowerCase();
    
    let replies = [];
    
    // Context-based suggestions
    if (lowerAura.includes('retail') || lowerUser.includes('retail')) {
      replies.push(
        { icon: Zap, text: "CRI requirements", query: "What CRI do you recommend for retail?" },
        { icon: Package, text: "Track lighting", query: "Show me track lighting options" },
        { icon: Mail, text: "Send me specs", query: "Can you send me detailed specifications?" }
      );
    } else if (lowerAura.includes('price') || lowerAura.includes('pricing')) {
      replies.push(
        { icon: Mail, text: "Email me quote", query: "Please send me a detailed quote" },
        { icon: Phone, text: "Discuss with team", query: "I'd like to discuss this with your team" },
        { icon: Package, text: "See alternatives", query: "Show me alternative options" }
      );
    } else if (lowerAura.includes('spec') || lowerAura.includes('technical')) {
      replies.push(
        { icon: Mail, text: "Send datasheets", query: "Please send me technical datasheets" },
        { icon: Zap, text: "Compare brands", query: "How does this compare to DeltaLight?" },
        { icon: Package, text: "See more products", query: "Show me similar products" }
      );
    } else {
      // Default helpful suggestions
      replies.push(
        { icon: Package, text: "Browse catalog", query: "Show me your product catalog" },
        { icon: Mail, text: "Get pricing", query: "Can you send me pricing information?" },
        { icon: Phone, text: "Speak to consultant", query: "I'd like to speak with someone" }
      );
    }
    
    setQuickReplies(replies.slice(0, 3)); // Max 3 quick replies
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const submitLead = async () => {
    if (!leadData.email || !sessionId) {
      toast.error('Please provide your email address');
      return;
    }

    try {
      await api.post('/aura/capture-lead', {
        session_id: sessionId,
        ...leadData
      });

      setShowLeadForm(false);
      toast.success('Thank you! AURA will send you the information shortly.');
      
      // Add confirmation message
      setMessages(prev => [...prev, {
        type: 'aura',
        content: "Lovely! I've received your details. You'll have the specs and pricing in your inbox within the hour. Do feel free to ask anything else! 💡",
        timestamp: new Date().toISOString()
      }]);
      
      speakMessage("Lovely! I've received your details.");

    } catch (error) {
      console.error('Lead capture error:', error);
      toast.error('Failed to submit. Please try again.');
    }
  };

  // Avatar button when closed
  if (!isOpen) {
    return (
      <div 
        className="fixed bottom-6 right-6 z-50 cursor-pointer group"
        onClick={() => setIsOpen(true)}
        data-testid="aura-chat-button"
      >
        <div className="relative">
          {/* Pulsing glow effect */}
          <div className="absolute inset-0 bg-accent rounded-full opacity-20 animate-ping"></div>
          
          {/* Avatar with gradient border */}
          <div className="relative w-16 h-16 rounded-full p-1 bg-gradient-to-br from-accent via-primary to-secondary hover:scale-110 transition-transform duration-300">
            <img 
              src="/aura-avatar.png" 
              alt="AURA" 
              className="w-full h-full rounded-full object-cover"
            />
          </div>
          
          {/* Sparkle badge */}
          <div className="absolute -top-1 -right-1 bg-accent text-accent-foreground rounded-full p-1.5 shadow-lg animate-pulse">
            <Sparkles className="w-4 h-4" />
          </div>
        </div>
        
        {/* Tooltip */}
        <div className="absolute bottom-full right-0 mb-3 px-4 py-2 bg-primary text-primary-foreground text-sm rounded-lg shadow-xl opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none">
          Chat with AURA - Your AI Lighting Consultant
          <div className="absolute top-full right-4 w-0 h-0 border-l-4 border-r-4 border-t-4 border-transparent border-t-primary"></div>
        </div>
      </div>
    );
  }

  // Minimized view
  if (isMinimized) {
    return (
      <Card 
        className="fixed bottom-6 right-6 w-[320px] z-50 shadow-2xl border-2 border-accent/20"
        data-testid="aura-chat-minimized"
      >
        <CardHeader className="bg-gradient-to-r from-primary via-accent/10 to-primary p-3 cursor-pointer" onClick={() => setIsMinimized(false)}>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="w-10 h-10 rounded-full p-0.5 bg-gradient-to-br from-accent to-primary">
                <img src="/aura-avatar.png" alt="AURA" className="w-full h-full rounded-full object-cover" />
              </div>
              <div>
                <CardTitle className="text-primary-foreground text-sm flex items-center gap-1">
                  AURA <Sparkles className="w-3 h-3 text-accent" />
                </CardTitle>
                <p className="text-xs text-primary-foreground/70">Click to expand</p>
              </div>
            </div>
            <Button 
              variant="ghost" 
              size="icon"
              className="text-primary-foreground hover:bg-primary-foreground/10 h-8 w-8"
              onClick={(e) => { e.stopPropagation(); setIsOpen(false); }}
            >
              <X className="w-4 h-4" />
            </Button>
          </div>
        </CardHeader>
      </Card>
    );
  }

  // Full chat widget
  return (
    <>
      <Card 
        className="fixed bottom-6 right-6 w-[320px] h-[520px] flex flex-col z-50 shadow-2xl border-2 border-accent/20 animate-in slide-in-from-bottom-4 duration-300"
        data-testid="aura-chat-widget"
      >
        {/* Header */}
        <CardHeader className="bg-gradient-to-r from-primary via-accent/10 to-primary p-3 border-b">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="relative">
                <div className="w-10 h-10 rounded-full p-0.5 bg-gradient-to-br from-accent to-primary">
                  <img 
                    src="/aura-avatar.png" 
                    alt="AURA" 
                    className="w-full h-full rounded-full object-cover"
                  />
                </div>
                <div className="absolute bottom-0 right-0 w-2.5 h-2.5 bg-green-500 rounded-full border-2 border-white"></div>
              </div>
              <div>
                <CardTitle className="text-primary-foreground text-sm flex items-center gap-1">
                  AURA <Sparkles className="w-3 h-3 text-accent" />
                </CardTitle>
                <p className="text-xs text-primary-foreground/70">Lighting Consultant</p>
              </div>
            </div>
            <div className="flex gap-1">
              <Button 
                variant="ghost" 
                size="icon"
                className={`text-primary-foreground hover:bg-primary-foreground/10 h-7 w-7 ${voiceEnabled ? 'bg-accent/30' : ''}`}
                onClick={() => setVoiceEnabled(!voiceEnabled)}
                title={voiceEnabled ? "Voice enabled" : "Voice disabled"}
              >
                {voiceEnabled ? <Volume2 className="w-3.5 h-3.5" /> : <VolumeX className="w-3.5 h-3.5" />}
              </Button>
              <Button 
                variant="ghost" 
                size="icon"
                className="text-primary-foreground hover:bg-primary-foreground/10 h-7 w-7"
                onClick={() => setIsMinimized(true)}
                title="Minimize"
              >
                <Minimize2 className="w-3.5 h-3.5" />
              </Button>
              <Button 
                variant="ghost" 
                size="icon"
                className="text-primary-foreground hover:bg-primary-foreground/10 h-7 w-7"
                onClick={() => setIsOpen(false)}
                data-testid="aura-close-button"
                title="Close"
              >
                <X className="w-3.5 h-3.5" />
              </Button>
            </div>
          </div>
        </CardHeader>

        {/* Messages */}
        <CardContent className="flex-1 p-3 overflow-hidden">
          <ScrollArea className="h-full pr-2">
            <div className="space-y-3">
              {messages.map((msg, idx) => (
                <div 
                  key={idx} 
                  className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'} animate-in fade-in-50 slide-in-from-bottom-2 duration-300`}
                  data-testid={`aura-message-${msg.type}`}
                >
                  {msg.type === 'aura' && (
                    <div className="w-7 h-7 rounded-full mr-2 flex-shrink-0 overflow-hidden">
                      <img src="/aura-avatar.png" alt="AURA" className="w-full h-full object-cover" />
                    </div>
                  )}
                  <div 
                    className={`max-w-[75%] rounded-2xl px-3 py-2 text-sm ${
                      msg.type === 'user' 
                        ? 'bg-accent text-accent-foreground ml-2' 
                        : 'bg-muted text-foreground'
                    }`}
                  >
                    <p className="whitespace-pre-wrap leading-relaxed">{msg.content}</p>
                    {msg.is_requesting_lead && !leadData.email && (
                      <Button 
                        size="sm" 
                        className="mt-2 w-full h-8 text-xs"
                        onClick={() => setShowLeadForm(true)}
                      >
                        <Mail className="w-3 h-3 mr-1" />
                        Share My Email
                      </Button>
                    )}
                  </div>
                </div>
              ))}
              {isTyping && (
                <div className="flex justify-start animate-in fade-in-50">
                  <div className="w-7 h-7 rounded-full mr-2">
                    <img src="/aura-avatar.png" alt="AURA" className="w-full h-full rounded-full object-cover" />
                  </div>
                  <div className="bg-muted rounded-2xl px-3 py-2">
                    <div className="flex gap-1">
                      <div className="w-2 h-2 bg-accent rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                      <div className="w-2 h-2 bg-accent rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                      <div className="w-2 h-2 bg-accent rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          </ScrollArea>
        </CardContent>

        {/* Quick Replies */}
        {quickReplies.length > 0 && !isTyping && (
          <div className="px-3 pb-2">
            <div className="flex flex-wrap gap-2">
              {quickReplies.map((reply, idx) => {
                const Icon = reply.icon;
                return (
                  <Button
                    key={idx}
                    variant="outline"
                    size="sm"
                    className="h-7 text-xs flex items-center gap-1 hover:bg-accent hover:text-accent-foreground transition-colors"
                    onClick={() => sendMessage(reply.query)}
                  >
                    <Icon className="w-3 h-3" />
                    {reply.text}
                  </Button>
                );
              })}
            </div>
          </div>
        )}

        {/* Input */}
        <div className="p-3 border-t bg-muted/20">
          <div className="flex gap-2 mb-2">
            <Input 
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask about lighting..."
              className="flex-1 h-9 text-sm"
              data-testid="aura-input"
              disabled={isTyping}
            />
            <Button 
              onClick={toggleVoiceListening}
              variant={isListening ? "default" : "outline"}
              size="icon"
              className="h-9 w-9"
              disabled={isTyping}
              title="Voice input"
            >
              {isListening ? <MicOff className="w-4 h-4 animate-pulse" /> : <Mic className="w-4 h-4" />}
            </Button>
            <Button 
              onClick={() => sendMessage()}
              disabled={!inputMessage.trim() || isTyping}
              size="icon"
              className="h-9 w-9"
              data-testid="aura-send-button"
            >
              <Send className="w-4 h-4" />
            </Button>
          </div>
          <p className="text-[10px] text-muted-foreground text-center">
            GPT-5.2 • {voiceEnabled && isSpeaking && '🔊 '}Lumibright
          </p>
        </div>
      </Card>

      {/* Lead Capture Dialog */}
      <Dialog open={showLeadForm} onOpenChange={setShowLeadForm}>
        <DialogContent className="sm:max-w-md">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <Mail className="w-5 h-5 text-accent" />
              Let's Stay Connected
            </DialogTitle>
          </DialogHeader>
          <div className="space-y-4 pt-4">
            <p className="text-sm text-muted-foreground">
              AURA would love to send you detailed specifications and pricing. Please share your details:
            </p>
            <div className="space-y-3">
              <div>
                <Label htmlFor="email" className="text-sm">Email Address *</Label>
                <Input 
                  id="email"
                  type="email"
                  placeholder="your.email@company.com"
                  value={leadData.email}
                  onChange={(e) => setLeadData({...leadData, email: e.target.value})}
                  data-testid="aura-lead-email"
                  className="h-9"
                />
              </div>
              <div>
                <Label htmlFor="name" className="text-sm">Your Name (Optional)</Label>
                <Input 
                  id="name"
                  placeholder="John Smith"
                  value={leadData.name}
                  onChange={(e) => setLeadData({...leadData, name: e.target.value})}
                  className="h-9"
                />
              </div>
              <div>
                <Label htmlFor="company" className="text-sm">Company/Project (Optional)</Label>
                <Input 
                  id="company"
                  placeholder="ABC Architects"
                  value={leadData.company}
                  onChange={(e) => setLeadData({...leadData, company: e.target.value})}
                  className="h-9"
                />
              </div>
            </div>
            <div className="flex gap-2 pt-2">
              <Button 
                variant="outline" 
                className="flex-1 h-9"
                onClick={() => setShowLeadForm(false)}
              >
                Maybe Later
              </Button>
              <Button 
                className="flex-1 h-9"
                onClick={submitLead}
                disabled={!leadData.email}
                data-testid="aura-submit-lead"
              >
                Send Details
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
};

export default AuraChat;
