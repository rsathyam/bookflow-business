// BookFlow Backend - Node.js/Express Server
// Run with: node bookflow_backend.js

const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const nodemailer = require('nodemailer');
const stripe = require('stripe')('sk_test_YOUR_STRIPE_SECRET_KEY'); // Replace with your Stripe key

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));
app.use(express.static('public')); // Serve static files (your HTML)

// Email configuration (using Gmail - replace with your credentials)
const transporter = nodemailer.createTransporter({
    service: 'gmail',
    auth: {
        user: 'hello@bookflow.co', // Replace with your email
        pass: 'your-app-password' // Replace with your app password
    }
});

// Contact form submission endpoint
app.post('/api/contact', async (req, res) => {
    try {
        const { name, email, phone, business, revenue, leads, message } = req.body;
        
        // Validate required fields
        if (!name || !email || !business || !revenue) {
            return res.status(400).json({ error: 'Missing required fields' });
        }

        // Calculate estimated ROI for their business
        const roiCalculation = calculateROI(business, revenue, leads || 25);
        
        // Send notification email to you
        const notificationEmail = {
            from: 'hello@bookflow.co',
            to: 'your-email@gmail.com', // Replace with your email
            subject: `New BookFlow Lead: ${name} - ${business}`,
            html: `
                <h2>New BookFlow Lead Submission</h2>
                <p><strong>Name:</strong> ${name}</p>
                <p><strong>Email:</strong> ${email}</p>
                <p><strong>Phone:</strong> ${phone || 'Not provided'}</p>
                <p><strong>Business Type:</strong> ${business}</p>
                <p><strong>Annual Revenue:</strong> ${revenue}</p>
                <p><strong>Monthly Leads:</strong> ${leads || 'Not provided'}</p>
                <p><strong>Message:</strong> ${message || 'None'}</p>
                
                <h3>Calculated ROI Potential:</h3>
                <p><strong>Current Conversion Rate:</strong> ${roiCalculation.currentConversion}%</p>
                <p><strong>Projected New Rate:</strong> ${roiCalculation.newConversion}%</p>
                <p><strong>Additional Annual Revenue:</strong> $${roiCalculation.additionalRevenue.toLocaleString()}</p>
                <p><strong>ROI on BookFlow Investment:</strong> ${roiCalculation.roiPercentage}%</p>
                
                <p><strong>Priority Level:</strong> ${roiCalculation.priority}</p>
                <p><strong>Recommended Follow-up:</strong> ${roiCalculation.followUpRecommendation}</p>
            `
        };

        await transporter.sendMail(notificationEmail);
        
        // Send confirmation email to prospect
        const confirmationEmail = {
            from: 'hello@bookflow.co',
            to: email,
            subject: 'Your Free BookFlow Conversion Audit',
            html: `
                <h2>Thanks for your interest in BookFlow, ${name}!</h2>
                
                <p>I've received your request for a free conversion audit. Based on the information you provided, here's what I found:</p>
                
                <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; margin: 20px 0;">
                    <h3>Your Estimated ROI Potential:</h3>
                    <ul>
                        <li><strong>Current estimated conversion rate:</strong> ${roiCalculation.currentConversion}%</li>
                        <li><strong>BookFlow projected rate:</strong> ${roiCalculation.newConversion}%</li>
                        <li><strong>Additional annual revenue potential:</strong> $${roiCalculation.additionalRevenue.toLocaleString()}</li>
                        <li><strong>ROI on BookFlow investment:</strong> ${roiCalculation.roiPercentage}%</li>
                    </ul>
                </div>
                
                <p><strong>Next Steps:</strong></p>
                <ol>
                    <li>I'll prepare a detailed conversion audit for your specific business</li>
                    <li>You'll receive it within 24 hours with personalized recommendations</li>
                    <li>We'll schedule a 15-minute call to review the findings (if you'd like)</li>
                </ol>
                
                <p>In the meantime, feel free to explore our live demo: <a href="https://bookflow.co">bookflow.co</a></p>
                
                <p>Questions? Just reply to this email.</p>
                
                <p>Best regards,<br>
                [Your Name]<br>
                Founder, BookFlow<br>
                hello@bookflow.co</p>
            `
        };

        await transporter.sendMail(confirmationEmail);
        
        // Store lead in database (implement your preferred database)
        await storeLeadInDatabase({
            name,
            email,
            phone,
            business,
            revenue,
            leads,
            message,
            roiCalculation,
            timestamp: new Date(),
            status: 'new'
        });
        
        res.json({ 
            success: true, 
            message: 'Thank you! Check your email for your conversion audit.',
            roi: roiCalculation
        });
        
    } catch (error) {
        console.error('Contact form error:', error);
        res.status(500).json({ error: 'Something went wrong. Please try again.' });
    }
});

// ROI calculation function
function calculateROI(businessType, revenueRange, monthlyLeads) {
    // Business type conversion rates and multipliers
    const businessData = {
        'coach': { baseConversion: 30, improvement: 2.5, avgProjectValue: 2500 },
        'consultant': { baseConversion: 35, improvement: 2.1, avgProjectValue: 5000 },
        'agency': { baseConversion: 40, improvement: 2.0, avgProjectValue: 3500 },
        'legal': { baseConversion: 45, improvement: 1.8, avgProjectValue: 4000 },
        'accounting': { baseConversion: 42, improvement: 1.9, avgProjectValue: 3000 },
        'other': { baseConversion: 35, improvement: 2.2, avgProjectValue: 3000 }
    };
    
    // Revenue range to annual revenue mapping
    const revenueMapping = {
        'under-200k': 150000,
        '200k-500k': 350000,
        '500k-1m': 750000,
        '1m-2m': 1500000,
        'over-2m': 2500000
    };
    
    const data = businessData[businessType] || businessData['other'];
    const annualRevenue = revenueMapping[revenueRange] || 350000;
    
    const currentConversion = data.baseConversion;
    const newConversion = Math.min(85, currentConversion * data.improvement);
    
    const currentClients = monthlyLeads * (currentConversion / 100) * 12;
    const newClients = monthlyLeads * (newConversion / 100) * 12;
    const additionalClients = newClients - currentClients;
    
    const additionalRevenue = additionalClients * data.avgProjectValue;
    
    // BookFlow investment
    const bookflowInvestment = 6500 + (650 * 12); // Setup + 1 year monthly
    const roiPercentage = Math.round(((additionalRevenue - bookflowInvestment) / bookflowInvestment) * 100);
    
    // Priority scoring
    let priority = 'Medium';
    let followUpRecommendation = 'Standard follow-up sequence';
    
    if (roiPercentage > 500 && additionalRevenue > 50000) {
        priority = 'HIGH';
        followUpRecommendation = 'Call within 2 hours, offer expedited onboarding';
    } else if (roiPercentage > 300) {
        priority = 'Medium-High';
        followUpRecommendation = 'Call within 24 hours, send detailed case study';
    }
    
    return {
        currentConversion,
        newConversion: Math.round(newConversion),
        additionalRevenue: Math.round(additionalRevenue),
        roiPercentage,
        priority,
        followUpRecommendation
    };
}

// Payment processing endpoint (for when they're ready to purchase)
app.post('/api/create-payment-intent', async (req, res) => {
    try {
        const { amount, currency = 'usd', packageType } = req.body;
        
        const paymentIntent = await stripe.paymentIntents.create({
            amount: amount * 100, // Stripe uses cents
            currency,
            metadata: {
                package: packageType,
                product: 'BookFlow Automation Setup'
            }
        });
        
        res.json({
            clientSecret: paymentIntent.client_secret
        });
        
    } catch (error) {
        console.error('Payment error:', error);
        res.status(500).json({ error: error.message });
    }
});

// Webhook for successful payments
app.post('/api/stripe-webhook', express.raw({ type: 'application/json' }), async (req, res) => {
    const sig = req.headers['stripe-signature'];
    let event;
    
    try {
        event = stripe.webhooks.constructEvent(req.body, sig, 'whsec_YOUR_WEBHOOK_SECRET');
    } catch (err) {
        console.error('Webhook signature verification failed:', err);
        return res.status(400).send(`Webhook Error: ${err.message}`);
    }
    
    if (event.type === 'payment_intent.succeeded') {
        const paymentIntent = event.data.object;
        
        // Send welcome email with next steps
        await sendWelcomeEmail(paymentIntent);
        
        // Update customer status in database
        await updateCustomerStatus(paymentIntent.metadata, 'paid');
        
        console.log('Payment succeeded:', paymentIntent.id);
    }
    
    res.json({ received: true });
});

// Database functions (implement with your preferred database)
async function storeLeadInDatabase(leadData) {
    // TODO: Implement database storage (MongoDB, PostgreSQL, etc.)
    console.log('Storing lead:', leadData.email);
}

async function updateCustomerStatus(metadata, status) {
    // TODO: Update customer status in database
    console.log('Updating customer status:', metadata, status);
}

async function sendWelcomeEmail(paymentIntent) {
    // TODO: Send welcome email with onboarding instructions
    console.log('Sending welcome email for payment:', paymentIntent.id);
}

// Health check endpoint
app.get('/api/health', (req, res) => {
    res.json({ status: 'OK', timestamp: new Date() });
});

// Start server
app.listen(PORT, () => {
    console.log(`BookFlow backend running on port ${PORT}`);
    console.log(`Visit: http://localhost:${PORT}`);
});

// Export for testing
module.exports = app;

/* 
SETUP INSTRUCTIONS:

1. Install dependencies:
   npm init -y
   npm install express cors body-parser nodemailer stripe

2. Replace placeholder values:
   - Stripe secret key
   - Email credentials  
   - Webhook secret
   - Your email address

3. Set up environment variables:
   - STRIPE_SECRET_KEY
   - EMAIL_USER
   - EMAIL_PASS
   - WEBHOOK_SECRET

4. Deploy to:
   - Heroku (free tier)
   - Railway
   - Digital Ocean App Platform
   - Or your preferred hosting

5. Update landing page form action to point to your deployed backend

6. Set up Stripe webhook endpoint in Stripe dashboard

This gives you:
✅ Contact form processing
✅ Automated email responses
✅ ROI calculations
✅ Payment processing ready
✅ Lead qualification scoring
✅ Customer status tracking
*/