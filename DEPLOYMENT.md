# 🚀 FRA Atlas Deployment Guide

This guide covers multiple deployment options for your FRA Atlas project. Choose the method that best fits your needs.

## 📋 Quick Deployment Options

### 🌟 **Option 1: Railway (Recommended - Free & Easy)**
Railway is perfect for Python Flask apps with minimal configuration.

1. **Sign up**: Go to [railway.app](https://railway.app) and sign up with GitHub
2. **Connect Repository**: 
   - Push your code to GitHub first (see Git Setup section)
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your FRA Atlas repository
3. **Automatic Deployment**: Railway will automatically detect Flask and deploy
4. **Custom Domain**: Get a free railway.app subdomain or connect your own

**Pros**: Free tier, automatic deployments, easy setup
**Cons**: Limited to 500 hours/month on free tier

---

### 🐳 **Option 2: Docker (Self-hosted)**
Deploy anywhere that supports Docker containers.

```bash
# Build the Docker image
docker build -t fra-atlas .

# Run the container
docker run -p 5001:5001 fra-atlas
```

Or use Docker Compose:
```bash
docker-compose up -d
```

**Pros**: Run anywhere, full control, consistent environment
**Cons**: Requires server management

---

### ☁️ **Option 3: Heroku (Traditional)**
Classic platform-as-a-service option.

1. **Install Heroku CLI**: [Download here](https://devcenter.heroku.com/articles/heroku-cli)
2. **Login and Create App**:
   ```bash
   heroku login
   heroku create your-fra-atlas-app
   ```
3. **Deploy**:
   ```bash
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main
   ```

**Pros**: Mature platform, add-ons ecosystem
**Cons**: No longer has free tier

---

### ⚡ **Option 4: Vercel (Serverless)**
Great for the frontend, but OCR functionality may be limited.

1. **Install Vercel CLI**: `npm i -g vercel`
2. **Deploy**: Run `vercel` in your project directory
3. **Follow prompts** to complete deployment

**Pros**: Global CDN, automatic HTTPS, fast deployment
**Cons**: Serverless limitations for heavy OCR processing

---

## 🔧 Pre-Deployment Setup

### 1. **Git Repository Setup** (Required for most platforms)

```bash
# Initialize git repository
git init

# Add all files
git add .

# Initial commit
git commit -m "Initial commit - FRA Atlas project"

# Add remote repository (replace with your GitHub repo URL)
git remote add origin https://github.com/yourusername/fra-atlas.git

# Push to GitHub
git push -u origin main
```

### 2. **Environment Variables** (Production settings)

Create these environment variables on your deployment platform:

- `FLASK_ENV=production`
- `PORT=5001` (or platform-specific port)
- Add any API keys you're using

### 3. **File Uploads Directory**

Most platforms need persistent storage setup:
- **Railway**: Use Railway's volume mounts
- **Heroku**: Use AWS S3 or similar cloud storage
- **Docker**: Use mounted volumes

## 🎯 **Recommended Deployment Steps**

### For Railway (Easiest):
1. Push code to GitHub
2. Connect Railway to your GitHub repo
3. Deploy automatically
4. Visit your live app at the provided URL

### For Docker (Self-hosted):
1. Install Docker on your server
2. Clone your repository
3. Run: `docker-compose up -d`
4. Access via your server's IP:5001

### For Heroku:
1. Install Heroku CLI
2. Create Heroku app
3. Push code via git
4. Scale web dyno: `heroku ps:scale web=1`

## 🔍 **Testing Your Deployment**

Once deployed, test these endpoints:
- `/` - Health check
- `/landing.html` - Landing page
- `/atlas.html` - Main atlas interface
- `/dashboard.html` - Analytics dashboard

## 🚨 **Production Considerations**

### Security:
- Set `debug=False` in production (already configured in app.py)
- Use HTTPS (most platforms provide this automatically)
- Implement rate limiting for API endpoints
- Add authentication for sensitive operations

### Performance:
- Consider using Gunicorn for production WSGI server
- Implement caching for frequent API calls
- Optimize image processing for large file uploads

### Monitoring:
- Set up error logging and monitoring
- Monitor OCR processing times
- Track API usage and performance

## 🆘 **Troubleshooting**

### Common Issues:

1. **"Module not found"**: Ensure all dependencies are in requirements.txt
2. **Port binding issues**: Check if your platform sets PORT environment variable
3. **OCR not working**: Verify Tesseract is installed on the platform
4. **File upload errors**: Ensure uploads directory exists and has write permissions

### Getting Help:

- Check deployment platform logs
- Test locally first with `python app.py`
- Verify all files are committed to git
- Check environment variables are set correctly

## 🎉 **Success!**

Once deployed successfully, your FRA Atlas will be live and accessible worldwide. Share the URL and start helping tribal communities with forest rights management!

---

**Need help?** Check the logs on your deployment platform or test locally first to identify issues.