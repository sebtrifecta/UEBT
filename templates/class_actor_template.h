#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FILENAME.generated.h"

CLASS_MACRO()
class MODULE_API CLASSNAME : public CLASS_TYPE
{
    GENERATED_BODY()
public:
    CLASSNAME();
protected:
	virtual void BeginPlay() override;
public:	
	virtual void Tick(float DeltaTime) override;
};