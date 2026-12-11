#ifndef CV79_ERROR_ROUTE_H
#define CV79_ERROR_ROUTE_H
#include "gameplay_route.h"
/* Zero is malformed; one is the unchanged successful encrypted envelope.
 * Error values match the pinned community GmeErrorCommand enum. */
enum { CV79_OK=1, CV79_RETRY=2, CV79_CLOSE=4, CV79_RETURN=6 };
int cv79_reply(int kind,const bf_response_v1 *r);
int cv79_next(int completed,int active,int outcome,int t,int m,int d,int next);
#endif
