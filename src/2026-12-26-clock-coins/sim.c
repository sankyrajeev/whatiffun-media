// ONE COIN, ONE CLOCK. Anodised coins float in zero-g under a clock's glass; the minute hand sweeps round and every coin it bats splits in two.
// gcc -O3 -march=native -ffast-math sim.c -o /tmp/clocksim -lm
// sim search | sim curve ANG SPEED | sim run ANGLE SPEED FIRST_T out.bin ev.txt   (px of the 1080x1920 frame, y down; FIRST_T = physics time of the first hit for slow motion, -1 = none)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define MAXN 600
static double CX=540,CY=1040,RC=420,HL=313,HWD=17,HUB=44,R0=40,RMIN=16.5,SHR=.9,VMIN=900,VMAX=1180,P0=.80,P1=.50,CDK=16,CD0=.045,SX=540,SY=1040+380; int LIMIT=400; double ROUGH=.06;
typedef struct{double x,y,vx,vy,r,cd,rot,w,age,ax;int gen,id;}B; static B b[MAXN]; static int n; static unsigned long long s;
static double U(){s^=s<<13;s^=s>>7;s^=s<<17;return (s%1000003)/1000003.0;}
static double th;   // hand angle (y down, so increasing = clockwise on screen); 12 o'clock = -pi/2
static int wall(B*p){double dx=p->x-CX,dy=p->y-CY,d=hypot(dx,dy),lim=RC-p->r;int hit=0;
 if(d>lim){double nx=dx/d,ny=dy/d;p->x=CX+nx*lim;p->y=CY+ny*lim;double vn=p->vx*nx+p->vy*ny;if(vn>0){p->vx-=2*vn*nx;p->vy-=2*vn*ny;hit=1;double a=(U()-.25)*ROUGH,c=cos(a),sn=sin(a),vx=p->vx;p->vx=vx*c-p->vy*sn;p->vy=vx*sn+p->vy*c;}}
 d=hypot(p->x-CX,p->y-CY);lim=HUB+p->r; if(d<lim&&d>1e-6){double nx=(p->x-CX)/d,ny=(p->y-CY)/d;p->x=CX+nx*lim;p->y=CY+ny*lim;double vn=p->vx*nx+p->vy*ny;if(vn<0){p->vx-=2*vn*nx;p->vy-=2*vn*ny;}}
 return hit;}
static int heads[40*40],nxt[MAXN];
static void collide(){const double C=80;memset(heads,-1,sizeof heads);for(int i=0;i<n;i++){int k=((int)((b[i].y-560)/C))*16+(int)((b[i].x-60)/C);if(k<0)k=0;if(k>1599)k=1599;nxt[i]=heads[k];heads[k]=i;}
 for(int i=0;i<n;i++){int gx=(b[i].x-60)/C,gy=(b[i].y-560)/C;for(int a=-1;a<2;a++)for(int c=-1;c<2;c++){int k=(gy+a)*16+gx+c;if(k<0||k>1599)continue;for(int j=heads[k];j>=0;j=nxt[j])if(j>i){double dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,RR=b[i].r+b[j].r,d2=dx*dx+dy*dy;if(d2<RR*RR&&d2>1e-9){double d=sqrt(d2);dx/=d;dy/=d;double o=(RR-d)*.5;b[i].x-=dx*o;b[i].y-=dy*o;b[j].x+=dx*o;b[j].y+=dy*o;double v=(b[i].vx-b[j].vx)*dx+(b[i].vy-b[j].vy)*dy;if(v>0){b[i].vx-=v*dx;b[i].vy-=v*dy;b[j].vx+=v*dx;b[j].vy+=v*dy;}}}}}}
static double per(){double k=n<3?0:fmin(1,log(n)/log(250));return P0-P1*k;}   // one turn of the hand, faster as it fills
// closest point of the hand (a capsule from the hub to the tip) to p: gap, normal, distance along the hand
static double handgap(B*p,double*nx,double*ny,double*t){double ux=cos(th),uy=sin(th),qx=p->x-CX,qy=p->y-CY,tt=qx*ux+qy*uy;if(tt<0)tt=0;if(tt>HL)tt=HL;
 double dx=qx-tt*ux,dy=qy-tt*uy,d=hypot(dx,dy);if(d<1e-6){dx=-uy;dy=ux;d=1;} *nx=dx/d;*ny=dy/d;*t=tt;return d-HWD-p->r;}
static double run(double ang,double sp,double FT,FILE*f,FILE*e,double*first,int*nearN,double tmax,int*frames){
 n=1;s=88172645463325252ULL;b[0]=(B){SX,SY,sp*cos(ang),sp*sin(ang),R0,0,.3,1.7,9,0,0,0};th=-M_PI/2;int ids=1;*first=-1;*nearN=0;double mind=1e9;
 const double dt=1.0/300; long st=0; int fr=0; double t=0; int tick=0;
 while(t<tmax){
  int k=(FT>0&&t>FT-.035&&t<FT+.075)?3:10;                    // slow motion round the first hit
  if(f){float h[4]={(float)n,(float)th,0,(float)t};fwrite(h,4,4,f);for(int i=0;i<n;i++){float o[8]={b[i].x,b[i].y,b[i].r,b[i].gen,b[i].id,b[i].rot,b[i].age,b[i].ax};fwrite(o,4,8,f);}}
  fr++; if(n>=LIMIT)break;
  for(int q=0;q<k;q++,st++){ t=st*dt; double om=2*M_PI/per(); th+=om*dt;
   int tk=(int)floor((th+M_PI/2)/(2*M_PI)*12); if(tk!=tick){tick=tk; if(e)fprintf(e,"S %.4f %d %d\n",t,n,tk%12); if(tk%12==0&&n==1){if(mind<70)(*nearN)++;mind=1e9;}}
   int m=n; for(int i=0;i<m;i++){B*p=&b[i];p->x+=p->vx*dt;p->y+=p->vy*dt;p->cd-=dt;p->rot+=p->w*dt;p->age+=dt; if(wall(p)&&e)fprintf(e,"W %.4f %.0f %.0f %d %d\n",t,p->x,p->y,p->gen,n);
    double nx,ny,tt,gap=handgap(p,&nx,&ny,&tt); if(n==1&&gap<mind)mind=gap;
    if(gap<0){double ux=cos(th),uy=sin(th),hvx=-om*tt*uy,hvy=om*tt*ux,hx=CX+tt*ux+nx*HWD,hy=CY+tt*uy+ny*HWD;
     if(p->cd<=0&&n<LIMIT){ if(*first<0)*first=t; double v=VMIN+(VMAX-VMIN)*U(),sp2=.35+.45*U(); p->gen++; double r=fmax(RMIN,p->r*SHR); p->r=r; p->cd=CD0*(1+CDK*n/LIMIT); p->age=0; p->ax=atan2(uy,ux);
      B c=*p; c.id=ids++; double cx=hx+nx*(r+1),cy=hy+ny*(r+1); p->x=cx-ux*r*1.02;p->y=cy-uy*r*1.02;c.x=cx+ux*r*1.02;c.y=cy+uy*r*1.02;
      double sn=sqrt(1-sp2*sp2); p->vx=v*(nx*sn-ux*sp2)+.4*hvx;p->vy=v*(ny*sn-uy*sp2)+.4*hvy; c.vx=v*(nx*sn+ux*sp2)+.4*hvx;c.vy=v*(ny*sn+uy*sp2)+.4*hvy; p->w=(U()-.5)*14;c.w=(U()-.5)*14; b[n++]=c;
      if(e)fprintf(e,"H %.4f %.0f %.0f %d %d %.3f %.3f\n",t,hx,hy,p->gen,n,nx,ny);}
     else { p->x=hx+nx*p->r;p->y=hy+ny*p->r; double vn=(p->vx-hvx)*nx+(p->vy-hvy)*ny; if(vn<0){p->vx-=2*vn*nx;p->vy-=2*vn*ny; if(e)fprintf(e,"B %.4f %.0f %.0f %d\n",t,hx,hy,n);} } }}
   collide(); for(int it=0;it<3;it++){ for(int i=0;i<n;i++){B*p=&b[i];double nx,ny,tt,gap=handgap(p,&nx,&ny,&tt);if(gap<0){double ux=cos(th),uy=sin(th),hvx=-om*tt*uy,hvy=om*tt*ux;p->x=CX+tt*ux+nx*(HWD+p->r);p->y=CY+tt*uy+ny*(HWD+p->r);double vn=(p->vx-hvx)*nx+(p->vy-hvy)*ny;if(vn<0){p->vx-=2*vn*nx;p->vy-=2*vn*ny;}}if(it<2)wall(p);} if(it<2&&n>120)collide(); }} }
 if(frames)*frames=fr; return n>=LIMIT?t:1e9;}
int main(int c,char**v){double fi;int nn,fr;
 if(getenv("P")){sscanf(getenv("P"),"%lf,%lf,%lf,%lf,%lf",&VMIN,&CD0,&P0,&P1,&CDK);VMAX=VMIN+280;}
 if(!strcmp(v[1],"search")){for(double sp=600;sp<=1000;sp+=25)for(double a=0;a<6.283;a+=.02){int L=LIMIT;LIMIT=2;run(a,sp,-1,0,0,&fi,&nn,3.2,0);LIMIT=L;if(fi<2.2||fi>2.9||nn<2||nn>4)continue;
   int c4,c6,c8;run(a,sp,-1,0,0,&fi,&nn,4,0);c4=n;run(a,sp,-1,0,0,&fi,&nn,6,0);c6=n;run(a,sp,-1,0,0,&fi,&nn,8,0);c8=n;double T=run(a,sp,-1,0,0,&fi,&nn,16,0);
   double sc=fabs(log(c4/10.))+fabs(log(c6/50.))+fabs(log(c8/200.))+fabs(T-10.8)*.5; printf("%.3f %.2f %.0f first %.2f near %d  %d %d %d limit %.2f\n",sc,a,sp,fi,nn,c4,c6,c8,T);}}
 else if(!strcmp(v[1],"curve")){double a=atof(v[2]),sp=atof(v[3]);for(double tm=3;tm<=13;tm+=1){run(a,sp,-1,0,0,&fi,&nn,tm,0);printf("t=%.0f n=%d  ",tm,n);}printf("first %.2f near %d\n",fi,nn);}
 else{FILE*f=fopen(v[5],"wb"),*e=fopen(v[6],"w");double T=run(atof(v[2]),atof(v[3]),atof(v[4]),f,e,&fi,&nn,16,&fr);printf("first %.3f limit %.3f near %d frames %d\n",fi,T,nn,fr);fclose(f);fclose(e);}}
