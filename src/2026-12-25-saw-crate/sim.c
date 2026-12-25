// ONE CUBE, ONE SAW. Candy cubes in a zero-g wooden crate; a spinning circular saw slides on a rail and saws every cube it touches in two.
// gcc -O3 -march=native -ffast-math sim.c -o /tmp/sawsim -lm
// sim search | sim run ANGLE SPEED FIRST_T out.bin ev.txt     (units = px of the 1080x1920 frame, y down; FIRST_T = physics time of first hit for slow motion, -1 = none)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define MAXN 700
static double CX=540,CY=1040,HW=440,HH=460,R=170,AMP=255,R0=46,RMIN=20,SHR=.9,VMIN=950,VMAX=1240,P0=.66,P1=.30,CDK=10,CD0=.07; int LIMIT=500;
typedef struct{double x,y,vx,vy,r,cd,rot,w,age,ax;int gen,id;}B; static B b[MAXN]; static int n; static unsigned long long s;
static double U(){s^=s<<13;s^=s>>7;s^=s<<17;return (s%1000003)/1000003.0;}
static double ph,spin;   // sweep phase (one unit = one sweep), blade spin angle
static double bladeX(double p){return CX-AMP*cos(M_PI*p);}   // starts at the left end
static int wall(B*p){int hit=0;double lo=CX-HW+p->r,hi=CX+HW-p->r,t=CY-HH+p->r,bo=CY+HH-p->r;
 if(p->x<lo){p->x=lo;if(p->vx<0){p->vx=-p->vx;hit=1;}} if(p->x>hi){p->x=hi;if(p->vx>0){p->vx=-p->vx;hit=1;}}
 if(p->y<t){p->y=t;if(p->vy<0){p->vy=-p->vy;hit=1;}} if(p->y>bo){p->y=bo;if(p->vy>0){p->vy=-p->vy;hit=1;}} return hit;}
static int heads[40*40],nxt[MAXN];
static void collide(){const double C=96;memset(heads,-1,sizeof heads);for(int i=0;i<n;i++){int k=((int)((b[i].y-500)/C))*16+(int)((b[i].x-60)/C);if(k<0)k=0;if(k>1599)k=1599;nxt[i]=heads[k];heads[k]=i;}
 for(int i=0;i<n;i++){int gx=(b[i].x-60)/C,gy=(b[i].y-500)/C;for(int a=-1;a<2;a++)for(int c=-1;c<2;c++){int k=(gy+a)*16+gx+c;if(k<0||k>1599)continue;for(int j=heads[k];j>=0;j=nxt[j])if(j>i){double dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,RR=b[i].r+b[j].r,d2=dx*dx+dy*dy;if(d2<RR*RR&&d2>1e-9){double d=sqrt(d2);dx/=d;dy/=d;double o=(RR-d)*.5;b[i].x-=dx*o;b[i].y-=dy*o;b[j].x+=dx*o;b[j].y+=dy*o;double v=(b[i].vx-b[j].vx)*dx+(b[i].vy-b[j].vy)*dy;if(v>0){b[i].vx-=v*dx;b[i].vy-=v*dy;b[j].vx+=v*dx;b[j].vy+=v*dy;}}}}}}
static double per(){double k=n<3?0:fmin(1,log(n)/log(300));return P0-P1*k;}   // sweep time, faster as it fills
// returns physics time of the limit
static double run(double ang,double sp,double FT,FILE*f,FILE*e,double*first,int*nearN,double tmax,int*frames){
 n=1;s=88172645463325252ULL;b[0]=(B){CX,CY-HH+R0+40,sp*cos(ang),sp*sin(ang),R0,0,.3,1.7,9,0,0,0};ph=0;spin=0;int ids=1;*first=-1;*nearN=0;double mind=1e9;double lp=0;
 const double dt=1.0/300; long st=0; int fr=0; double t=0;
 while(t<tmax){
  int k=(FT>0&&t>FT-.035&&t<FT+.075)?3:10;                    // slow motion round the first hit: 3 substeps per frame instead of 10
  if(f){float h[4]={(float)n,(float)bladeX(ph),(float)spin,(float)t};fwrite(h,4,4,f);for(int i=0;i<n;i++){float o[8]={b[i].x,b[i].y,b[i].r,b[i].gen,b[i].id,b[i].rot,b[i].age,b[i].ax};fwrite(o,4,8,f);}}
  fr++; if(n>=LIMIT)break;
  for(int q=0;q<k;q++,st++){ t=st*dt; double bx0=bladeX(ph); ph+=dt/per(); double bx=bladeX(ph),bv=(bx-bx0)/dt; spin-=dt*2*M_PI*2.2;
   if((int)ph!=(int)lp){if(e)fprintf(e,"S %.4f %d %d\n",t,n,(int)ph%2); if(n==1){if(mind<70){(*nearN)++;}mind=1e9;}} lp=ph;
   int m=n; for(int i=0;i<m;i++){B*p=&b[i];p->x+=p->vx*dt;p->y+=p->vy*dt;p->cd-=dt;p->rot+=p->w*dt;p->age+=dt; if(wall(p)&&e)fprintf(e,"W %.4f %.0f %.0f %d %d\n",t,p->x,p->y,p->gen,n);
    double dx=p->x-bx,dy=p->y-CY,d=hypot(dx,dy),gap=d-R-p->r; if(n==1&&gap<mind)mind=gap;
    if(gap<0){double nx=dx/d,ny=dy/d,tx=-ny,ty=nx;
     if(p->cd<=0&&n<LIMIT){ if(*first<0)*first=t; double v=VMIN+(VMAX-VMIN)*U(),sp2=.35+.45*U(); p->gen++; double r=fmax(RMIN,p->r*SHR); p->r=r; p->cd=CD0*(1+CDK*n/LIMIT); p->age=0; p->ax=atan2(ty,tx);
      B c=*p; c.id=ids++; double cx=bx+nx*(R+r+1),cy=CY+ny*(R+r+1); p->x=cx-tx*r*1.02;p->y=cy-ty*r*1.02;c.x=cx+tx*r*1.02;c.y=cy+ty*r*1.02;
      double sn=sqrt(1-sp2*sp2); p->vx=v*(nx*sn-tx*sp2)+.4*bv;p->vy=v*(ny*sn-ty*sp2); c.vx=v*(nx*sn+tx*sp2)+.4*bv;c.vy=v*(ny*sn+ty*sp2); p->w=(U()-.5)*14;c.w=(U()-.5)*14; b[n++]=c;
      if(e)fprintf(e,"H %.4f %.0f %.0f %d %d %.3f %.3f\n",t,bx+nx*R,CY+ny*R,p->gen,n,nx,ny);}
     else { p->x=bx+nx*(R+p->r);p->y=CY+ny*(R+p->r); double vn=(p->vx-bv)*nx+p->vy*ny; if(vn<0){p->vx-=2*vn*nx;p->vy-=2*vn*ny; if(e)fprintf(e,"B %.4f %.0f %.0f %d\n",t,bx+nx*R,CY+ny*R,n);} } }}
   collide(); for(int it=0;it<3;it++){ for(int i=0;i<n;i++){B*p=&b[i];double dx=p->x-bx,dy=p->y-CY,d=hypot(dx,dy),gap=d-R-p->r;if(gap<0&&d>1e-6){double nx=dx/d,ny=dy/d;p->x=bx+nx*(R+p->r);p->y=CY+ny*(R+p->r);double vn=(p->vx-bv)*nx+p->vy*ny;if(vn<0){p->vx-=2*vn*nx;p->vy-=2*vn*ny;}if(it<2)wall(p);}} if(it<2&&n>150)collide(); }} }
 if(frames)*frames=fr; return n>=LIMIT?t:1e9;}
int main(int c,char**v){double fi;int nn,fr;
 if(getenv("P")){sscanf(getenv("P"),"%lf,%lf,%lf,%lf,%lf,%lf,%lf,%lf",&R,&AMP,&HH,&VMIN,&CD0,&P0,&P1,&CDK);VMAX=VMIN+290;}
 if(!strcmp(v[1],"search")){for(double sp=700;sp<=1000;sp+=25)for(double a=0;a<6.283;a+=.02){int L=LIMIT;LIMIT=2;run(a,sp,-1,0,0,&fi,&nn,3.2,0);LIMIT=L;if(fi<2.2||fi>2.9||nn<2||nn>4)continue;
   int c4,c6,c8;run(a,sp,-1,0,0,&fi,&nn,4,0);c4=n;run(a,sp,-1,0,0,&fi,&nn,6,0);c6=n;run(a,sp,-1,0,0,&fi,&nn,8,0);c8=n;double T=run(a,sp,-1,0,0,&fi,&nn,16,0);
   double sc=fabs(log(c4/10.))+fabs(log(c6/50.))+fabs(log(c8/200.))+fabs(T-10.8)*.5; printf("%.3f %.2f %.0f first %.2f near %d  %d %d %d limit %.2f\n",sc,a,sp,fi,nn,c4,c6,c8,T);}}
 else if(!strcmp(v[1],"curve")){double a=atof(v[2]),sp=atof(v[3]);for(double tm=3;tm<=13;tm+=1){double T=run(a,sp,-1,0,0,&fi,&nn,tm,0);printf("t=%.0f n=%d  ",tm,n);}printf("\n");}
 else{FILE*f=fopen(v[5],"wb"),*e=fopen(v[6],"w");double T=run(atof(v[2]),atof(v[3]),atof(v[4]),f,e,&fi,&nn,16,&fr);printf("first %.3f limit %.3f near %d frames %d\n",fi,T,nn,fr);fclose(f);fclose(e);}}
