// ONE BALL, ONE AXE. Balls in a zero-g rounded glass tank; a pendulum axe splits every ball it touches. gcc -O3 -march=native -ffast-math sim.c -o sim -lm
// sim search | sim run ANGLE SPEED out.bin ev.txt     units = px of the 1080x1920 frame, y down
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define MAXN 4000
#define SUB 10
static const double CX=540,CY=1010,HW=425,HH=530,RC=150,PX=540,PY=505,LEN=585; int LIMIT=1000;
typedef struct{double x,y,vx,vy,r,cd;int gen,id;}B; static B b[MAXN]; static int n; static unsigned long long s;
static double U(){s^=s<<13;s^=s>>7;s^=s<<17;return (s%1000003)/1000003.0;}
static double phase; static double thetaOf(double p){return 0.46*cos(M_PI*p);}
// double-bitted axe: convex cutting edges left and right, notched top and bottom. Signed distance (roughly).
static double axeDist(double x,double y,double th){double dx=x-PX,dy=y-PY,c=cos(th),q=sin(th);double u=fabs(dx*q+dy*c-LEN),t=fabs(dx*c-dy*q);
 double e=150-55*fmin(1,u*u/27225.0),g=t<16?60:60+105*pow(fmin(1,(t-16)/79),1.6);double a=t-e,d=u-g;if(a<0&&d<0)return fmax(a,d);return hypot(fmax(a,0),fmax(d,0));}
static int wall(B*p){double dx=p->x-CX,dy=p->y-CY,ix=HW-RC,iy=HH-RC,qx=fabs(dx)-ix,qy=fabs(dy)-iy,nx,ny,d;
 if(qx>0&&qy>0){double l=hypot(qx,qy);d=l-RC;nx=qx/l;ny=qy/l;}else if(qx-RC>qy-RC){d=qx-RC;nx=1;ny=0;}else{d=qy-RC;nx=0;ny=1;}
 if(dx<0)nx=-nx; if(dy<0)ny=-ny; d+=p->r; if(d<=0)return 0; p->x-=nx*d;p->y-=ny*d; double v=p->vx*nx+p->vy*ny; if(v>0){p->vx-=2*v*nx;p->vy-=2*v*ny;return 1;} return 0;}
static int heads[64*80],nxt[MAXN];
static void collide(){const double C=46;memset(heads,-1,sizeof heads);for(int i=0;i<n;i++){int k=((int)((b[i].y-440)/C))*32+(int)((b[i].x-80)/C);if(k<0)k=0;if(k>5000)k=5000;nxt[i]=heads[k];heads[k]=i;}
 for(int i=0;i<n;i++){int gx=(b[i].x-80)/C,gy=(b[i].y-440)/C;for(int a=-1;a<2;a++)for(int c=-1;c<2;c++){int k=(gy+a)*32+gx+c;if(k<0||k>5000)continue;for(int j=heads[k];j>=0;j=nxt[j])if(j>i){double dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,R=b[i].r+b[j].r,d2=dx*dx+dy*dy;if(d2<R*R&&d2>1e-9){double d=sqrt(d2);dx/=d;dy/=d;double o=(R-d)*.5;b[i].x-=dx*o;b[i].y-=dy*o;b[j].x+=dx*o;b[j].y+=dy*o;double v=(b[i].vx-b[j].vx)*dx+(b[i].vy-b[j].vy)*dy;if(v>0){b[i].vx-=v*dx;b[i].vy-=v*dy;b[j].vx+=v*dx;b[j].vy+=v*dy;}}}}}}
// returns frame of the limit; near = closeness score of the misses, first = first hit frame
static int run(double ang,double sp,FILE*f,FILE*e,double*near,int*first,int maxf,int*nearN){
 n=1;s=88172645463325252ULL;b[0]=(B){540,1330,sp*cos(ang),sp*sin(ang),26,0,0,0};phase=0;int ids=1;*first=-1;*near=0;*nearN=0;double mind=1e9;double lp=0;
 for(int fr=0;fr<maxf;fr++){ if(f){float h[2]={(float)n,(float)thetaOf(phase)};fwrite(h,4,2,f);for(int i=0;i<n;i++){float o[5]={b[i].x,b[i].y,b[i].r,b[i].gen,b[i].id};fwrite(o,4,5,f);}}
  if(n>=LIMIT)return fr;
  for(int q=0;q<SUB;q++){double dt=1.0/30/SUB,t=fr/30.0+q*dt; double k=n<3?0:fmin(1,log(n)/log(200)); double per=.86-.42*k; phase+=dt/per; double th=thetaOf(phase);
   if((int)phase!=(int)lp){if(e)fprintf(e,"S %.4f %d\n",t,n); if(n==1){if(mind<60){*near+=60-mind;(*nearN)++;}mind=1e9;}} lp=phase;
   int m=n; for(int i=0;i<m;i++){B*p=&b[i];p->x+=p->vx*dt;p->y+=p->vy*dt;p->cd-=dt; if(wall(p)&&e)fprintf(e,"W %.4f %.0f %d %d\n",t,p->x,p->gen,n);
    double d=axeDist(p->x,p->y,th)-p->r; if(n==1&&d<mind)mind=d;
    if(d<0&&p->cd<=0&&n<LIMIT){ if(*first<0)*first=fr; double v=hypot(p->vx,p->vy),a=atan2(p->vy,p->vx),w=.45+.5*U(); p->gen+=1; double r=fmax(11.5,p->r*.9); p->r=r; p->cd=.2; B c=*p; c.id=ids++; double nx=-sin(a),ny=cos(a); p->x-=nx*r;p->y-=ny*r;c.x+=nx*r;c.y+=ny*r; v=fmin(1000,fmax(620,v)); p->vx=v*cos(a-w);p->vy=v*sin(a-w);c.vx=v*cos(a+w);c.vy=v*sin(a+w); b[n++]=c; if(e)fprintf(e,"H %.4f %.0f %d %d\n",t,p->x,p->gen,n);}}
   collide();} }
 return maxf;}
int main(int c,char**v){double nr;int fi,nn; if(!strcmp(v[1],"search")){for(double sp=640;sp<=860;sp+=10)for(double a=0;a<6.283;a+=.01){int L=LIMIT;LIMIT=2;run(a,sp,0,0,&nr,&fi,130,&nn);LIMIT=L;if(fi<78||fi>104||nn<2)continue;int e=run(a,sp,0,0,&nr,&fi,900,&nn);printf("%.1f %d %d %d %.2f %.0f\n",nr,nn,fi,e,a,sp);}}
 else{FILE*f=fopen(v[4],"wb"),*e=fopen(v[5],"w");int r=run(atof(v[2]),atof(v[3]),f,e,&nr,&fi,900,&nn);printf("first hit %d limit at %d misses %d\n",fi,r,nn);fclose(f);fclose(e);}}
