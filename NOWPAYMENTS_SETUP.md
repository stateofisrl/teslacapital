# NOWPayments API Integration Guide

## Overview
NOWPayments provides automated cryptocurrency payment processing with real-time verification, eliminating manual deposit approvals.

## Step 1: Get NOWPayments API Credentials

1. **Create Account**: Go to https://nowpayments.io and sign up
2. **Get API Key**: 
   - Navigate to Settings → API Keys
   - Generate a new API key
   - Copy your API key (starts with `NP-`)
3. **Get IPN Secret**: 
   - Go to Settings → IPN
   - Copy your IPN secret key (for webhook verification)

## Step 2: Add Environment Variables

Add these to your `.env` file (local) or Render environment variables (production):

```bash
# NOWPayments Configuration
NOWPAYMENTS_API_KEY=your_api_key_here
NOWPAYMENTS_IPN_SECRET=your_ipn_secret_here
NOWPAYMENTS_SANDBOX=True  # Set to False for production
```

## Step 3: Install Required Package

```bash
pip install requests
```

Already installed in your project.

## Step 4: Implementation Files Created

The following files have been created for you:

1. **apps/deposits/nowpayments.py** - NOWPayments API client
2. **apps/deposits/views.py** - Updated with NOWPayments endpoints
3. **apps/deposits/urls.py** - Added webhook endpoint

## Step 5: Configure Webhook URL (IPN)

In your NOWPayments dashboard:

1. Go to Settings → IPN Settings
2. Set IPN Callback URL:
   - **Local**: `http://127.0.0.1:8001/api/deposits/nowpayments/callback/`
   - **Production**: `https://your-app.onrender.com/api/deposits/nowpayments/callback/`

## Step 6: Update Django Settings

The configuration has been added to your settings.py automatically.

## How It Works

### User Flow:
1. User selects cryptocurrency and amount
2. System creates a NOWPayments invoice
3. User gets a payment address and exact amount to send
4. User sends crypto to that address
5. NOWPayments monitors the blockchain
6. When payment is confirmed, webhook notifies your system
7. System automatically credits user's account

### Manual Flow (Current):
1. User uploads screenshot/transaction ID
2. Admin manually verifies and approves
3. Admin credits account

## API Endpoints

### Create Payment
```
POST /api/deposits/nowpayments/create/
{
    "cryptocurrency": "BTC",
    "amount_usd": 100.00
}

Response:
{
    "payment_id": "123456",
    "pay_address": "bc1q...",
    "pay_amount": 0.00234,
    "pay_currency": "BTC",
    "order_id": "deposit_123",
    "payment_url": "https://nowpayments.io/payment/..."
}
```

### Check Payment Status
```
GET /api/deposits/nowpayments/status/{payment_id}/

Response:
{
    "payment_status": "waiting|confirming|confirmed|finished|failed",
    "pay_amount": 0.00234,
    "actually_paid": 0.00234,
    "outcome_amount": 100.00
}
```

### Webhook (Automatic)
```
POST /api/deposits/nowpayments/callback/
```
This endpoint receives automatic updates from NOWPayments when payment status changes.

## Testing

### Sandbox Mode:
- Set `NOWPAYMENTS_SANDBOX=True`
- Use NOWPayments sandbox environment
- Test payments without real crypto

### Production Mode:
- Set `NOWPAYMENTS_SANDBOX=False`
- Real cryptocurrency transactions
- Real blockchain confirmations

## Migration Strategy

You can run both systems in parallel:
1. Keep current manual deposit system
2. Add NOWPayments as an option
3. Let users choose: "Quick Payment" (NOWPayments) or "Manual Upload"
4. Gradually transition as users prefer automated flow

## Supported Cryptocurrencies

NOWPayments supports 300+ cryptocurrencies including:
- BTC (Bitcoin)
- ETH (Ethereum)
- USDT (all networks)
- USDC
- BNB
- LTC
- XRP
- ADA
- And many more

## Security Features

✓ **Webhook Verification**: IPN secret validates all callbacks
✓ **Payment Uniqueness**: Each payment has unique address
✓ **Automatic Refunds**: Under/overpayments handled automatically
✓ **Real-time Monitoring**: Blockchain confirmations tracked
✓ **Fraud Prevention**: NOWPayments validates all transactions

## Costs

NOWPayments charges approximately:
- **0.5%** transaction fee for most cryptocurrencies
- No monthly fees
- No setup fees
- Pay only when you receive payments

## Next Steps

1. ✅ Files created (nowpayments.py, updated views)
2. ⏳ Add environment variables
3. ⏳ Test in sandbox mode
4. ⏳ Configure production webhook
5. ⏳ Update frontend to show payment options

## Support

- **NOWPayments Docs**: https://documenter.getpostman.com/view/7907941/S1a32n38
- **Support**: support@nowpayments.io
- **Status Page**: https://status.nowpayments.io

---

**Need Help?** The integration is ready. Just add your API keys and test!
