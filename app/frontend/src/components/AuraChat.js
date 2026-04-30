import React, { useState, useEffect, useRef } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Badge } from './ui/badge';
import { ScrollArea } from './ui/scroll-area';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from './ui/dialog';
import { MessageCircle, X, Send, Sparkles, Mail } from 'lucide-react';
import { toast } from 'sonner';
import api from '../lib/api';

export const AuraChat = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [isMinimized, setIsMinimized] = useState(true);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [isTyping, setIsTyping] = useState(false);
  const [showLeadForm, setShowLeadForm] = useState(false);
  const [leadData, setLeadData] = useState({ email: '', name: '', company: '' });
  const messagesEndRef = useRef(null);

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
        content: "Good day! I'm AURA, Lumibright's lighting consultant. Whether you're specifying for a retail project or seeking the perfect ambiance for hospitality, I'm here to help. What can I illuminate for you today? ✨",
        timestamp: new Date().toISOString()
      }]);
    }
  }, []);

  const sendMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage = {
      type: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsTyping(true);

    try {
      const response = await api.post('/aura/chat', {
        message: inputMessage,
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

      // If AURA is requesting lead info, show form after a delay
      if (response.is_requesting_lead || response.message_count >= 3) {
        setTimeout(() => {
          if (!leadData.email) {
            // setShowLeadForm(true);
          }
        }, 2000);
      }

    } catch (error) {
      console.error('Chat error:', error);
      toast.error('Failed to send message. Please try again.');
    } finally {
      setIsTyping(false);
    }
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

    } catch (error) {
      console.error('Lead capture error:', error);
      toast.error('Failed to submit. Please try again.');
    }
  };

  if (!isOpen) {
    return (
      <div 
        className="fixed bottom-6 right-6 z-50 cursor-pointer hover:scale-105 transition-transform"
        onClick={() => setIsOpen(true)}
        data-testid="aura-chat-button"
      >
        <div className="relative">
          {/* Pulsing glow effect */}
          <div className="absolute inset-0 bg-accent rounded-full opacity-30 animate-ping"></div>
          
          {/* Avatar with gradient border */}
          <div className="relative w-16 h-16 rounded-full p-1 bg-gradient-to-br from-accent via-primary to-secondary">
            <img 
              src="/aura-avatar.png" 
              alt="AURA" 
              className="w-full h-full rounded-full object-cover"
            />
          </div>
          
          {/* Sparkle badge */}
          <div className="absolute -top-1 -right-1 bg-accent text-accent-foreground rounded-full p-1.5 shadow-lg">
            <Sparkles className="w-4 h-4" />
          </div>
        </div>
        
        {/* Tooltip */}
        <div className="absolute bottom-full right-0 mb-2 px-3 py-1 bg-primary text-primary-foreground text-sm rounded shadow-lg whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity">
          Chat with AURA
        </div>
      </div>
    );
  }

  return (
    <>
      {/* Chat Widget */}
      <Card 
        className="fixed bottom-6 right-6 w-[380px] h-[600px] flex flex-col z-50 shadow-2xl border-2 border-accent/20"
        data-testid="aura-chat-widget"
      >
        {/* Header */}
        <CardHeader className="bg-gradient-to-r from-primary via-accent/10 to-primary p-4 border-b">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="relative">
                <div className="w-12 h-12 rounded-full p-0.5 bg-gradient-to-br from-accent to-primary">
                  <img 
                    src="/aura-avatar.png" 
                    alt="AURA" 
                    className="w-full h-full rounded-full object-cover"
                  />
                </div>
                <div className="absolute bottom-0 right-0 w-3 h-3 bg-green-500 rounded-full border-2 border-white"></div>
              </div>
              <div>
                <CardTitle className="text-primary-foreground text-lg flex items-center gap-2">
                  AURA
                  <Sparkles className="w-4 h-4 text-accent" />
                </CardTitle>
                <p className="text-xs text-primary-foreground/80">Lighting Consultant</p>
              </div>
            </div>
            <div className="flex gap-2">
              <Button 
                variant="ghost" 
                size="icon"
                className="text-primary-foreground hover:bg-primary-foreground/10"
                onClick={() => setIsMinimized(!isMinimized)}
              >
                <Mail className="w-4 h-4" />
              </Button>
              <Button 
                variant="ghost" 
                size="icon"
                className="text-primary-foreground hover:bg-primary-foreground/10"
                onClick={() => setIsOpen(false)}
                data-testid="aura-close-button"
              >
                <X className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </CardHeader>

        {/* Messages */}
        <CardContent className="flex-1 p-4 overflow-hidden">
          <ScrollArea className="h-full pr-4">
            <div className="space-y-4">
              {messages.map((msg, idx) => (
                <div 
                  key={idx} 
                  className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
                  data-testid={`aura-message-${msg.type}`}
                >
                  {msg.type === 'aura' && (
                    <div className="w-8 h-8 rounded-full mr-2 flex-shrink-0 overflow-hidden">
                      <img src="/aura-avatar.png" alt="AURA" className="w-full h-full object-cover" />
                    </div>
                  )}
                  <div 
                    className={`max-w-[75%] rounded-2xl px-4 py-3 ${
                      msg.type === 'user' 
                        ? 'bg-accent text-accent-foreground ml-2' 
                        : 'bg-muted text-foreground'
                    }`}
                  >
                    <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                    {msg.is_requesting_lead && !leadData.email && (
                      <Button 
                        size="sm" 
                        className="mt-2 w-full"
                        onClick={() => setShowLeadForm(true)}
                      >
                        <Mail className="w-3 h-3 mr-2" />
                        Share My Email
                      </Button>
                    )}
                  </div>
                </div>
              ))}
              {isTyping && (
                <div className="flex justify-start">
                  <div className="w-8 h-8 rounded-full mr-2">
                    <img src="/aura-avatar.png" alt="AURA" className="w-full h-full rounded-full object-cover" />
                  </div>
                  <div className="bg-muted rounded-2xl px-4 py-3">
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

        {/* Input */}
        <div className="p-4 border-t bg-muted/30">
          <div className="flex gap-2">
            <Input 
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask me about lighting solutions..."
              className="flex-1"
              data-testid="aura-input"
              disabled={isTyping}
            />
            <Button 
              onClick={sendMessage}
              disabled={!inputMessage.trim() || isTyping}
              size="icon"
              data-testid="aura-send-button"
            >
              <Send className="w-4 h-4" />
            </Button>
          </div>
          <p className="text-xs text-muted-foreground mt-2 text-center">
            Powered by GPT-5.2 • Lumibright Lighting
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
                <Label htmlFor="email">Email Address *</Label>
                <Input 
                  id="email"
                  type="email"
                  placeholder="your.email@company.com"
                  value={leadData.email}
                  onChange={(e) => setLeadData({...leadData, email: e.target.value})}
                  data-testid="aura-lead-email"
                />
              </div>
              <div>
                <Label htmlFor="name">Your Name (Optional)</Label>
                <Input 
                  id="name"
                  placeholder="John Smith"
                  value={leadData.name}
                  onChange={(e) => setLeadData({...leadData, name: e.target.value})}
                />
              </div>
              <div>
                <Label htmlFor="company">Company/Project (Optional)</Label>
                <Input 
                  id="company"
                  placeholder="ABC Architects"
                  value={leadData.company}
                  onChange={(e) => setLeadData({...leadData, company: e.target.value})}
                />
              </div>
            </div>
            <div className="flex gap-2">
              <Button 
                variant="outline" 
                className="flex-1"
                onClick={() => setShowLeadForm(false)}
              >
                Maybe Later
              </Button>
              <Button 
                className="flex-1"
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
