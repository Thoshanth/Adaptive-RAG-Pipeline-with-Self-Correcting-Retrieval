# 🚀 Quick Deployment Checklist

## ✅ Pre-Deployment

- [ ] Test locally: `uvicorn src.main:app --reload`
- [ ] Verify data ingestion works
- [ ] Test sample queries
- [ ] Check all environment variables in `.env`
- [ ] Commit all changes to Git
- [ ] Push to GitHub

## 🎯 Railway Deployment (Recommended)

### 1. Setup (5 minutes)

- [ ] Go to https://railway.app
- [ ] Sign up with GitHub
- [ ] Click "New Project" → "Deploy from GitHub repo"
- [ ] Select your repository

### 2. Configure (3 minutes)

- [ ] Go to Variables tab
- [ ] Add environment variables from `.env`:
  ```
  NVIDIA_API_KEY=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
  NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
  NVIDIA_LLM_MODEL=nvidia/nemotron-mini-4b-instruct
  NVIDIA_EMBEDDING_MODEL=nvidia/llama-nemotron-embed-1b-v2
  CONFIDENCE_THRESHOLD=0.40
  MAX_REWRITE_ATTEMPTS=1
  TOP_K_RETRIEVAL=8
  TOP_K_FINAL=3
  ```

### 3. Deploy (2 minutes)

- [ ] Railway auto-deploys on push
- [ ] Wait for build to complete
- [ ] Check deployment logs
- [ ] Copy your app URL: `https://your-app.railway.app`

### 4. Test (2 minutes)

- [ ] Visit: `https://your-app.railway.app/docs`
- [ ] Test health endpoint: `https://your-app.railway.app/health`
- [ ] Ingest sample data:
  ```bash
  curl -X POST "https://your-app.railway.app/ingest" \
    -H "Content-Type: application/json" \
    -d '{"file_path": "data/sample_ai.txt", "source_name": "ai"}'
  ```
- [ ] Test query:
  ```bash
  curl -X POST "https://your-app.railway.app/query" \
    -H "Content-Type: application/json" \
    -d '{"query": "What is machine learning?"}'
  ```

## 🎨 Alternative: Render

### 1. Setup

- [ ] Go to https://render.com
- [ ] Sign up with GitHub
- [ ] Click "New" → "Web Service"
- [ ] Connect repository

### 2. Configure

- [ ] Render auto-detects `render.yaml`
- [ ] Add `NVIDIA_API_KEY` in Environment tab
- [ ] Click "Create Web Service"

### 3. Deploy

- [ ] Wait 3-5 minutes
- [ ] Check logs for errors
- [ ] Copy URL: `https://your-app.onrender.com`

### 4. Test

- [ ] Same as Railway testing steps above

## 🔧 Post-Deployment

### Monitoring

- [ ] Set up UptimeRobot: https://uptimerobot.com
  - Monitor: `https://your-app.railway.app/health`
  - Interval: 5 minutes
  - Alert: Email

### Performance

- [ ] Check response times (should be < 2s)
- [ ] Monitor error rates
- [ ] Verify metrics endpoint works

### Documentation

- [ ] Update README with your deployment URL
- [ ] Share API docs link: `https://your-app.railway.app/docs`
- [ ] Document any custom configuration

## 🎯 Success Criteria

Your deployment is successful when:

✅ Health endpoint returns `{"status": "ok"}`  
✅ API docs are accessible  
✅ Sample query returns valid response  
✅ Response time < 2 seconds  
✅ No errors in logs  
✅ Uptime monitor is active  

## 🆘 Troubleshooting

### Build Fails

- Check Dockerfile syntax
- Verify all files are committed
- Check build logs for errors

### App Crashes

- Check environment variables
- Review application logs
- Verify NVIDIA API key is valid

### Slow Responses

- Check NVIDIA API rate limits
- Verify network connectivity
- Review performance metrics

### Out of Memory

- Reduce `TOP_K_RETRIEVAL` to 5
- Use in-memory storage (no Redis)
- Optimize chunk size

## 📞 Support

- **Railway**: https://railway.app/help
- **Render**: https://render.com/docs
- **Project Issues**: Open GitHub issue

---

## 🎉 You're Live!

Once all checkboxes are complete, your RAG system is:

✅ **Deployed** - Running 24/7  
✅ **Accessible** - Public API endpoint  
✅ **Monitored** - Uptime tracking  
✅ **Free** - $0/month hosting  

**Share your API:** `https://your-app.railway.app/docs`

---

**Total Time: ~15 minutes** ⏱️  
**Total Cost: $0** 💰  
**Uptime: 24/7** 🚀
