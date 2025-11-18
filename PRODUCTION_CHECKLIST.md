# Production Deployment Checklist

## Pre-Deployment

- [ ] **API Key Setup**
  - [ ] Obtain OpenAI API key
  - [ ] Add to `.env` file
  - [ ] Never commit `.env` to git
  - [ ] Use environment variable in production

- [ ] **Configuration**
  - [ ] Review all environment variables in `.env.example`
  - [ ] Set appropriate `ARXIV_MAX_RESULTS` for your use case
  - [ ] Set `DEBUG=false` in production
  - [ ] Choose correct `CHAT_MODEL` for your needs

- [ ] **Testing**
  - [ ] Test locally with stub data (no API key)
  - [ ] Test locally with API key (real data)
  - [ ] Run `pytest tests/` successfully
  - [ ] Verify all imports work: `python -c "from app.workflows.research_pipeline import ResearchPipeline"`

- [ ] **Dependencies**
  - [ ] All binary wheels available (no compilation)
  - [ ] Requirements tested on target Python version (3.10+)
  - [ ] `faiss-cpu` installed correctly

## Deployment Preparation

- [ ] **Docker Setup**
  - [ ] Dockerfile builds successfully: `docker build -t app:latest .`
  - [ ] Docker Compose runs: `docker-compose up`
  - [ ] Health checks pass
  - [ ] All environment variables pass to container

- [ ] **Security**
  - [ ] `.gitignore` includes `.env` and secrets
  - [ ] No API keys in code
  - [ ] No credentials in comments
  - [ ] Use secrets manager (AWS Secrets Manager, Vault)

- [ ] **Documentation**
  - [ ] README.md up to date
  - [ ] DEPLOYMENT.md matches your deployment method
  - [ ] Environment variables documented
  - [ ] Known issues documented

## Deployment

- [ ] **Infrastructure**
  - [ ] Compute instance provisioned (EC2, App Engine, etc.)
  - [ ] Sufficient disk space for data/
  - [ ] Network security groups configured
  - [ ] SSL/TLS certificates installed

- [ ] **Deployment**
  - [ ] Code deployed and running
  - [ ] Environment variables set in production
  - [ ] Logs accessible and monitoring
  - [ ] Health checks passing

- [ ] **Verification**
  - [ ] Application loads at deployment URL
  - [ ] Can submit query and get results
  - [ ] Papers fetch from ArXiv (if API key set)
  - [ ] Summaries generate correctly
  - [ ] No errors in logs

## Post-Deployment

- [ ] **Monitoring**
  - [ ] Application logs monitored
  - [ ] Error alerts configured
  - [ ] Performance metrics tracked
  - [ ] API usage monitored (OpenAI costs)

- [ ] **Maintenance**
  - [ ] Backup strategy in place for data/
  - [ ] Update schedule established
  - [ ] Security patches monitored
  - [ ] Dependencies kept current

- [ ] **Scaling**
  - [ ] Load balancing configured if needed
  - [ ] Database/vector store scalable
  - [ ] Cache strategy for high traffic
  - [ ] Rate limiting implemented

## Rollback Plan

- [ ] Previous version available
- [ ] Database backup available
- [ ] Rollback procedure documented
- [ ] Estimated rollback time defined
- [ ] Communication plan for incidents

## Performance Targets

- [ ] Query response time < 30 seconds
- [ ] Paper fetching < 10 seconds
- [ ] Embedding generation < 15 seconds
- [ ] 99.9% uptime target
- [ ] API rate limits respected

## Cost Optimization

- [ ] OpenAI usage monitored
- [ ] Spot instances used if applicable
- [ ] Unused resources removed
- [ ] Budget alerts configured
- [ ] Cost projections accurate

## Security Audit

- [ ] No secrets in logs
- [ ] No secrets in Git history: `git log --all -S OPENAI`
- [ ] HTTPS enforced
- [ ] Input validation tested
- [ ] Rate limiting functional
- [ ] CORS policy correct

## Success Criteria

✅ All tests passing  
✅ Zero production incidents on day 1  
✅ Real paper data fetching correctly  
✅ User queries returning accurate results  
✅ Performance within targets  
✅ Monitoring alerts working  
✅ Logs accessible and clean  

---

## Emergency Contacts

- **DevOps Lead**: [Name, Phone, Email]
- **On-Call Rotation**: [Details]
- **Escalation Path**: [Details]

## Post-Launch Review (48 hours)

- [ ] Monitor application performance
- [ ] Check error logs
- [ ] Review API usage costs
- [ ] User feedback collected
- [ ] Document lessons learned
- [ ] Update runbooks if needed
