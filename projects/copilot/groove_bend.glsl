// Each crease reacts to one dry contact. The center stays joined. A small
// delay in the lower tip makes the change travel back through the stock.
if(study>0){
    float j=floor(serial*.5);
    float lag=time*60.-(69.+3.81*j)-sign(side)*1.56;
    float give=exp(-pow(abs(lag/8.35),2.));
    float follow=exp(-pow(abs((lag-12.)/8.4),2.));
    float fold=give-.268*follow;
    float depth=fold*y;
    float impulse=exp(-pow(abs((time*60.-2.)/2.5),2.));
    float shock=impulse*exp(-pow(abs((j-2.)/1.1),2.))*y;
    q.z+=depth*119.-shock*3.8;
    q.y+=side*(-16.*fold*fold+4.*sin(phase)*fold)*y;
    q.x+=fold*y*(15.+8.*wave);
}
